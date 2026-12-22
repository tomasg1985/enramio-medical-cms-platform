from pydantic import BaseModel

class UserClinicRoleCreate(BaseModel):
    user_id: int
    clinic_id: int
    role_id: int
    

class UserClinicRoleResponse(BaseModel):
    user_id: int
    clinic_id:  int
    role_id: int
    
    model_config = {
        "from_attributes": True
    }