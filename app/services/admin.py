"""
Admin Service
Handles admin user operations.
"""

from typing import Optional
from bson import ObjectId

from app.database import DatabaseManager
from app.models.admin import AdminModel
from app.services.auth import AuthService


class AdminService:
    """
    Admin service class.
    Provides admin user management operations.
    """
    
    COLLECTION_NAME = "admins"
    
    @classmethod
    async def get_by_email(cls, email: str) -> Optional[AdminModel]:
        """
        Get admin by email address.
        
        Args:
            email: Admin email to search for
            
        Returns:
            AdminModel if found, None otherwise
        """
        collection = DatabaseManager.get_collection(cls.COLLECTION_NAME)
        doc = await collection.find_one({"email": email.lower()})
        
        if doc:
            return AdminModel.from_mongo(doc)
        return None
    
    @classmethod
    async def get_by_id(cls, admin_id: str) -> Optional[AdminModel]:
        """
        Get admin by ID.
        
        Args:
            admin_id: Admin ID to search for
            
        Returns:
            AdminModel if found, None otherwise
        """
        collection = DatabaseManager.get_collection(cls.COLLECTION_NAME)
        
        try:
            doc = await collection.find_one({"_id": ObjectId(admin_id)})
            if doc:
                return AdminModel.from_mongo(doc)
        except Exception:
            pass
        
        return None
    
    @classmethod
    async def authenticate(cls, email: str, password: str) -> Optional[AdminModel]:
        """
        Authenticate admin with email and password.
        
        Args:
            email: Admin email
            password: Plain text password
            
        Returns:
            AdminModel if authentication successful, None otherwise
        """
        admin = await cls.get_by_email(email)
        
        if not admin:
            return None
        
        if not AuthService.verify_password(password, admin.password_hash):
            return None
        
        return admin
    
    @classmethod
    async def create(
        cls,
        email: str,
        password: str,
        organization_id: str,
        organization_name: str
    ) -> AdminModel:
        """
        Create a new admin user.
        
        Args:
            email: Admin email address
            password: Plain text password (will be hashed)
            organization_id: Associated organization ID
            organization_name: Associated organization name
            
        Returns:
            Created AdminModel
        """
        collection = DatabaseManager.get_collection(cls.COLLECTION_NAME)
        
        admin = AdminModel(
            email=email.lower(),
            password_hash=AuthService.hash_password(password),
            organization_id=organization_id,
            organization_name=organization_name
        )
        
        admin_dict = admin.to_dict()
        if "_id" in admin_dict:
            del admin_dict["_id"]
        
        result = await collection.insert_one(admin_dict)
        admin.id = str(result.inserted_id)
        
        return admin
    
    @classmethod
    async def update(
        cls,
        admin_id: str,
        email: Optional[str] = None,
        password: Optional[str] = None,
        organization_name: Optional[str] = None
    ) -> Optional[AdminModel]:
        """
        Update an admin user.
        
        Args:
            admin_id: Admin ID to update
            email: New email (optional)
            password: New password (optional, will be hashed)
            organization_name: New organization name (optional)
            
        Returns:
            Updated AdminModel if found, None otherwise
        """
        collection = DatabaseManager.get_collection(cls.COLLECTION_NAME)
        
        update_data = {}
        if email:
            update_data["email"] = email.lower()
        if password:
            update_data["password_hash"] = AuthService.hash_password(password)
        if organization_name:
            update_data["organization_name"] = organization_name
        
        if not update_data:
            return await cls.get_by_id(admin_id)
        
        await collection.update_one(
            {"_id": ObjectId(admin_id)},
            {"$set": update_data}
        )
        
        return await cls.get_by_id(admin_id)
    
    @classmethod
    async def delete_by_organization(cls, organization_id: str) -> int:
        """
        Delete all admins for an organization.
        
        Args:
            organization_id: Organization ID
            
        Returns:
            Number of deleted admins
        """
        collection = DatabaseManager.get_collection(cls.COLLECTION_NAME)
        result = await collection.delete_many({"organization_id": organization_id})
        return result.deleted_count
