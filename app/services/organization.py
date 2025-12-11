"""
Organization Service
Handles organization CRUD operations and dynamic collection management.
"""

from datetime import datetime
from typing import Optional, Tuple
from bson import ObjectId

from app.database import DatabaseManager
from app.models.organization import OrganizationModel
from app.services.admin import AdminService


class OrganizationService:
    """
    Organization service class.
    Provides organization management with dynamic collection creation.
    """
    
    COLLECTION_NAME = "organizations"
    
    @classmethod
    async def get_by_name(cls, name: str) -> Optional[OrganizationModel]:
        """
        Get organization by name.
        
        Args:
            name: Organization name to search for
            
        Returns:
            OrganizationModel if found, None otherwise
        """
        collection = DatabaseManager.get_collection(cls.COLLECTION_NAME)
        doc = await collection.find_one({"name": name})
        
        if doc:
            return OrganizationModel.from_mongo(doc)
        return None
    
    @classmethod
    async def get_by_id(cls, org_id: str) -> Optional[OrganizationModel]:
        """
        Get organization by ID.
        
        Args:
            org_id: Organization ID to search for
            
        Returns:
            OrganizationModel if found, None otherwise
        """
        collection = DatabaseManager.get_collection(cls.COLLECTION_NAME)
        
        try:
            doc = await collection.find_one({"_id": ObjectId(org_id)})
            if doc:
                return OrganizationModel.from_mongo(doc)
        except Exception:
            pass
        
        return None
    
    @classmethod
    async def name_exists(cls, name: str) -> bool:
        """Check if an organization name already exists."""
        org = await cls.get_by_name(name)
        return org is not None
    
    @classmethod
    async def create(
        cls,
        name: str,
        admin_email: str,
        admin_password: str
    ) -> Tuple[OrganizationModel, dict]:
        """
        Create a new organization with admin user.
        
        Args:
            name: Organization name
            admin_email: Admin email address
            admin_password: Admin password
            
        Returns:
            Tuple of (OrganizationModel, admin_info dict)
            
        Raises:
            ValueError: If organization name already exists
        """
        # Check if name exists
        if await cls.name_exists(name):
            raise ValueError(f"Organization '{name}' already exists")
        
        # Check if admin email is already in use
        existing_admin = await AdminService.get_by_email(admin_email)
        if existing_admin:
            raise ValueError(f"Email '{admin_email}' is already registered")
        
        # Create dynamic collection for organization
        collection_name = await DatabaseManager.create_org_collection(name)
        
        # Create organization document
        org_collection = DatabaseManager.get_collection(cls.COLLECTION_NAME)
        
        org = OrganizationModel(
            name=name,
            collection_name=collection_name
        )
        
        org_dict = org.to_dict()
        if "_id" in org_dict:
            del org_dict["_id"]
        
        result = await org_collection.insert_one(org_dict)
        org_id = str(result.inserted_id)
        org.id = org_id
        
        # Create admin user
        admin = await AdminService.create(
            email=admin_email,
            password=admin_password,
            organization_id=org_id,
            organization_name=name
        )
        
        # Update organization with admin reference
        await org_collection.update_one(
            {"_id": result.inserted_id},
            {"$set": {"admin_id": admin.id}}
        )
        org.admin_id = admin.id
        
        admin_info = {
            "admin_id": admin.id,
            "email": admin.email
        }
        
        return org, admin_info
    
    @classmethod
    async def update(
        cls,
        current_name: str,
        new_name: Optional[str] = None,
        new_email: Optional[str] = None,
        new_password: Optional[str] = None
    ) -> Tuple[OrganizationModel, int]:
        """
        Update an organization.
        If name changes, creates new collection and syncs data.
        
        Args:
            current_name: Current organization name
            new_name: New organization name (optional)
            new_email: New admin email (optional)
            new_password: New admin password (optional)
            
        Returns:
            Tuple of (Updated OrganizationModel, documents_synced count)
            
        Raises:
            ValueError: If organization not found or new name already exists
        """
        # Get current organization
        org = await cls.get_by_name(current_name)
        if not org:
            raise ValueError(f"Organization '{current_name}' not found")
        
        documents_synced = 0
        old_collection_name = org.collection_name
        
        # Handle name change with collection sync
        if new_name and new_name != current_name:
            # Check if new name exists
            if await cls.name_exists(new_name):
                raise ValueError(f"Organization '{new_name}' already exists")
            
            # Create new collection
            new_collection_name = await DatabaseManager.create_org_collection(new_name)
            
            # Sync data from old to new collection
            documents_synced = await DatabaseManager.sync_collection_data(
                old_collection_name,
                new_collection_name
            )
            
            # Update organization document
            org_collection = DatabaseManager.get_collection(cls.COLLECTION_NAME)
            await org_collection.update_one(
                {"_id": ObjectId(org.id)},
                {
                    "$set": {
                        "name": new_name,
                        "collection_name": new_collection_name,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            org.name = new_name
            org.collection_name = new_collection_name
        
        # Update admin if needed
        if org.admin_id and (new_email or new_password):
            await AdminService.update(
                admin_id=org.admin_id,
                email=new_email,
                password=new_password,
                organization_name=new_name if new_name else None
            )
        
        # Update timestamp
        org_collection = DatabaseManager.get_collection(cls.COLLECTION_NAME)
        await org_collection.update_one(
            {"_id": ObjectId(org.id)},
            {"$set": {"updated_at": datetime.utcnow()}}
        )
        
        # Refetch to get updated data
        org = await cls.get_by_id(org.id)
        
        return org, documents_synced
    
    @classmethod
    async def delete(cls, name: str, requesting_admin_id: str) -> bool:
        """
        Delete an organization and its collection.
        Only the organization's admin can delete it.
        
        Args:
            name: Organization name to delete
            requesting_admin_id: ID of admin requesting deletion
            
        Returns:
            True if deleted successfully
            
        Raises:
            ValueError: If organization not found
            PermissionError: If requesting admin is not authorized
        """
        # Get organization
        org = await cls.get_by_name(name)
        if not org:
            raise ValueError(f"Organization '{name}' not found")
        
        # Verify authorization
        if org.admin_id != requesting_admin_id:
            raise PermissionError("Only the organization admin can delete this organization")
        
        # Delete organization collection
        await DatabaseManager.delete_org_collection(org.collection_name)
        
        # Delete associated admins
        await AdminService.delete_by_organization(org.id)
        
        # Delete organization document
        org_collection = DatabaseManager.get_collection(cls.COLLECTION_NAME)
        await org_collection.delete_one({"_id": ObjectId(org.id)})
        
        return True
    
    @classmethod
    async def get_admin_email(cls, org: OrganizationModel) -> Optional[str]:
        """Get the admin email for an organization."""
        if org.admin_id:
            admin = await AdminService.get_by_id(org.admin_id)
            if admin:
                return admin.email
        return None
