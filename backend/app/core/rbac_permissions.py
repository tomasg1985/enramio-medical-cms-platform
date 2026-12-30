"""Catálogo oficial y único de permisos RBAC."""
_PERMISSION_ACTIONS = {
    "clinic": ("manage",),
    "patients": ("read", "create", "update", "deactivate"),
    "patient_contacts": ("read", "create", "update", "delete"),
    "professionals": ("read", "create", "update", "deactivate"),
    "specialties": ("read", "create", "update", "deactivate"),
    "professional_specialties": ("read", "assign", "remove"),
    "appointments": ("read", "create", "update", "cancel"),
    "medical_records": ("read", "create", "update"),
    "medical_documents": ("read", "create", "update", "delete"),
    "studies": ("read", "create", "update", "delete"),
    "prescriptions": ("read", "create", "update", "cancel"),
    "prescription_items": ("read", "create", "update", "delete"),
    "medications": ("read", "create", "update", "deactivate"),
    "active_ingredients": ("read", "create", "update", "deactivate"),
    "medication_presentations": ("read", "create", "update", "deactivate"),
    "medication_active_ingredients": ("read", "assign", "remove"),
    "insurances": ("read", "create", "update", "deactivate"),
    "plans": ("read", "create", "update", "deactivate"),
    "insurance_plans": ("read", "assign", "remove"),
    "users": ("read", "create", "update", "deactivate"),
    "user_clinics": ("read", "assign", "remove"),
    "user_clinic_roles": ("read", "assign", "remove"),
    "roles": ("read", "create", "update", "deactivate", "assign_permissions"),
    "clinic_modules": ("read", "enable", "disable"),
    "tenants": ("read", "create", "update", "deactivate"),
    "modules": ("read", "create", "update", "deactivate"),
    "permissions": ("read", "create", "update", "deactivate"),
    "audit_logs": ("read",),
    "system_logs": ("read",),
}
PERMISSION_CATALOG = frozenset(
    (resource, action)
    for resource, actions in _PERMISSION_ACTIONS.items()
    for action in actions
)

# Solo PLATFORM_SUPERADMIN puede conceder estos privilegios.
# permissions:read se excluye deliberadamente: la política restringe
# únicamente las operaciones de escritura del catálogo.
PLATFORM_ONLY_PERMISSIONS = frozenset(
    {("tenants", action) for action in _PERMISSION_ACTIONS["tenants"]}
    | {("modules", action) for action in _PERMISSION_ACTIONS["modules"]}
    | {("permissions", action) for action in ("create", "update", "deactivate")}
    | {("system_logs", "read")}
)


def is_supported_permission(resource: str, action: str) -> bool:
    return (resource.strip().lower(), action.strip().lower()) in PERMISSION_CATALOG
