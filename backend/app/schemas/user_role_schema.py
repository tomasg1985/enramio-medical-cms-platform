from pydantic import BaseModel, ConfigDict


class UserRoleResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    user_id: int
    role_id: int