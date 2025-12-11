"""
Organization Routes
REST API endpoints for organization management.
"""

from fastapi import APIRouter, HTTPException, status, Depends, Query

from app.schemas.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
    OrganizationDeleteRequest,
    MessageResponse
)
from app.services.organization import OrganizationService
from app.dependencies import get_current_admin
from app.models.admin import AdminModel


router = APIRouter(prefix="/org", tags=["Organization"])


@router.post(
    "/create",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create Organization",
    description="Create a new organization with an admin user and dynamic collection."
)
async def create_organization(data: OrganizationCreate):
    """
    Create a new organization.
    
    - Validates that organization name doesn't exist
    - Creates a new MongoDB collection for the organization
    - Creates an admin user for the organization
    - Stores metadata in the master database
    
    **Request Body:**
    - `organization_name`: Unique name for the organization
    - `email`: Admin email address
    - `password`: Admin password (min 8 characters)
    
    **Returns:**
    - Success message with organization metadata
    """
    try:
        org, admin_info = await OrganizationService.create(
            name=data.organization_name,
            admin_email=data.email,
            admin_password=data.password
        )
        
        return MessageResponse(
            message=f"Organization '{org.name}' created successfully",
            success=True,
            data={
                "organization_id": org.id,
                "organization_name": org.name,
                "collection_name": org.collection_name,
                "admin_id": admin_info["admin_id"],
                "admin_email": admin_info["email"],
                "created_at": org.created_at.isoformat()
            }
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create organization: {str(e)}"
        )


@router.get(
    "/get",
    response_model=OrganizationResponse,
    summary="Get Organization",
    description="Fetch organization details by name."
)
async def get_organization(
    organization_name: str = Query(..., description="Name of the organization to fetch")
):
    """
    Get organization details by name.
    
    **Query Parameters:**
    - `organization_name`: Name of the organization to look up
    
    **Returns:**
    - Organization details including ID, name, collection name, and timestamps
    
    **Errors:**
    - 404: Organization not found
    """
    org = await OrganizationService.get_by_name(organization_name)
    
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization '{organization_name}' not found"
        )
    
    # Get admin email
    admin_email = await OrganizationService.get_admin_email(org)
    
    return OrganizationResponse(
        id=org.id,
        name=org.name,
        collection_name=org.collection_name,
        admin_email=admin_email,
        created_at=org.created_at,
        updated_at=org.updated_at
    )


@router.put(
    "/update",
    response_model=MessageResponse,
    summary="Update Organization",
    description="Update organization details. If name changes, syncs data to new collection."
)
async def update_organization(data: OrganizationUpdate):
    """
    Update an organization.
    
    - If the organization name changes, creates a new collection and syncs existing data
    - Can update admin email and/or password
    
    **Request Body:**
    - `organization_name`: Current organization name (required)
    - `new_organization_name`: New name (optional)
    - `email`: New admin email (optional)
    - `password`: New admin password (optional)
    
    **Returns:**
    - Success message with updated organization details and sync count
    """
    try:
        org, docs_synced = await OrganizationService.update(
            current_name=data.organization_name,
            new_name=data.new_organization_name,
            new_email=data.email,
            new_password=data.password
        )
        
        response_data = {
            "organization_id": org.id,
            "organization_name": org.name,
            "collection_name": org.collection_name,
            "updated_at": org.updated_at.isoformat()
        }
        
        if docs_synced > 0:
            response_data["documents_synced"] = docs_synced
        
        return MessageResponse(
            message=f"Organization '{org.name}' updated successfully",
            success=True,
            data=response_data
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update organization: {str(e)}"
        )


@router.delete(
    "/delete",
    response_model=MessageResponse,
    summary="Delete Organization",
    description="Delete an organization. Requires authentication as the organization admin."
)
async def delete_organization(
    data: OrganizationDeleteRequest,
    current_admin: AdminModel = Depends(get_current_admin)
):
    """
    Delete an organization.
    
    - **Requires authentication** - Only the organization's admin can delete it
    - Deletes the organization's collection and all associated data
    - Removes admin users associated with the organization
    
    **Request Body:**
    - `organization_name`: Name of the organization to delete
    
    **Headers:**
    - `Authorization: Bearer <token>` - JWT token from admin login
    
    **Returns:**
    - Success message confirming deletion
    
    **Errors:**
    - 401: Unauthorized (invalid or missing token)
    - 403: Forbidden (not the organization's admin)
    - 404: Organization not found
    """
    try:
        await OrganizationService.delete(
            name=data.organization_name,
            requesting_admin_id=current_admin.id
        )
        
        return MessageResponse(
            message=f"Organization '{data.organization_name}' deleted successfully",
            success=True,
            data={
                "deleted_organization": data.organization_name,
                "deleted_by": current_admin.email
            }
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete organization: {str(e)}"
        )
