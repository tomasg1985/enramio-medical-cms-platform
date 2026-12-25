# Medical CMS Platform

> Plataforma SaaS modular para la gestión integral de clínicas, consultorios y profesionales de la salud.

---

## Estado del proyecto

**En desarrollo activo — backend del MVP en construcción.**

Medical CMS Platform está orientado inicialmente al mercado argentino y busca centralizar la gestión administrativa y clínica de múltiples clínicas, consultorios y profesionales de la salud.

El desarrollo se realiza de forma incremental. Las prioridades son:

- Modelo de dominio y relaciones correctas.
- Aislamiento multi-clínica (multi-tenant / multi-clinic).
- Separación de responsabilidades y arquitectura modular.
- Seguridad, autenticación y autorización.
- Pruebas automatizadas y validaciones sobre PostgreSQL.
- Trazabilidad y auditoría de operaciones.
- Documentación de decisiones técnicas y aprendizaje aplicado.

Este README describe el estado observado en el snapshot del repositorio de la rama `develop`, commit `a9bba0f` (`chore(infra): migrar entorno Docker y preservar datos de PostgreSQL`, 2026-12-23). La presencia de un modelo, servicio o endpoint en el código no significa por sí sola que el flujo esté terminado, integrado, autorizado o probado de extremo a extremo.

## Alcance y criterio de lectura del documento

Este README consolida el documento descriptivo original con la revisión técnica del repositorio disponible al **24/12/2026**. La información de estado se basa en el snapshot identificado como rama `develop`, commit `a9bba0f`. No implica que el repositorio remoto haya sido actualizado después de ese commit.

**Prelación:** si una descripción funcional o de arquitectura de la referencia de dominio contradice el estado técnico actual, prevalece el estado técnico actual documentado en las secciones iniciales. Los nombres de entidades y campos de la referencia conservan el vocabulario del diseño compartido; confirmar siempre el código y las migraciones antes de implementar cambios.

## Objetivos del sistema

La plataforma contempla, de manera progresiva:

- Gestionar múltiples clínicas, consultorios y sucursales.
- Administrar usuarios, profesionales y especialidades.
- Gestionar pacientes y sus asociaciones con clínicas.
- Administrar agendas, disponibilidad y turnos.
- Incorporar historias clínicas, evoluciones, documentos y estudios.
- Gestionar prescripciones y medicamentos.
- Incorporar auditoría y registros del sistema.
- Gestionar pagos, finanzas e inventario en etapas posteriores.
- Incorporar notificaciones e integraciones externas mediante APIs oficiales.
- Evaluar módulos de automatización e inteligencia artificial en fases posteriores.

El alcance de este repositorio de trabajo es técnico: backend, persistencia, seguridad, pruebas e infraestructura del MVP. Las decisiones de marca, investigación comercial y diseño de pantallas se mantienen separadas.

---

## Stack tecnológico

### Backend

- Python 3.13.
- FastAPI.
- SQLAlchemy 2.x.
- Psycopg 3.
- Pydantic 2.
- Alembic.
- Pytest.
- Autenticación propia mediante JWT y hash de credenciales con Argon2id.

### Persistencia e infraestructura

- PostgreSQL 17.
- Docker.
- Docker Compose.

### Frontend

La interfaz se mantiene separada del backend. La base prevista es HTML5, CSS3 y JavaScript. El frontend no es actualmente el foco de este espacio técnico.

No incorporar nuevas tecnologías o servicios de infraestructura sin evaluar primero su necesidad, complejidad, compatibilidad y costo de mantenimiento.

---

## Arquitectura backend

Se mantiene una arquitectura modular por capas:

```text
Cliente HTTP
    │
    ▼
Routes / API
    │
    ▼
Schemas (Pydantic)
    │
    ▼
Services
    │
    ▼
Repositories
    │
    ▼
Models (SQLAlchemy)
    │
    ▼
PostgreSQL
```

Responsabilidades:

- **Routes / API:** exponen endpoints, reciben solicitudes, resuelven dependencias y traducen resultados y excepciones a respuestas HTTP.
- **Schemas:** validan y serializan los datos de entrada y salida.
- **Services:** contienen reglas de negocio, validaciones de dominio y coordinación de operaciones.
- **Repositories:** encapsulan consultas y persistencia.
- **Models:** representan entidades y relaciones de la base de datos.
- **Security / dependencies:** resuelven autenticación y, cuando se complete, autorización de las solicitudes.
- **Alembic:** versiona y aplica cambios en el esquema de PostgreSQL.

Se prioriza código explícito, comprensible y fácil de mantener. No introducir abstracciones genéricas (por ejemplo, repositorios o servicios base) sin una justificación concreta.

---

## Entorno de desarrollo

El entorno de trabajo conocido es Windows 11, Visual Studio Code, PowerShell y un entorno virtual Python ubicado en `backend/.venv`.

El repositorio de trabajo actual se denomina `enramio-medical-cms-platform` y la rama de desarrollo es `develop`. La rama estable prevista es `main`.

Activación del entorno virtual desde la carpeta `backend`:

```powershell
.\.venv\Scripts\Activate.ps1
```

Inicio local de FastAPI desde `backend`:

```powershell
python -m uvicorn app.main:app --reload
```

Si el lanzador `uvicorn` conserva una ruta anterior después de mover o renombrar el proyecto, utilizar `python -m uvicorn` desde el entorno virtual activo. Si el entorno virtual fue movido, recrearlo en la nueva ubicación e instalar las dependencias del proyecto.

La documentación detallada de instalación y configuración se encuentra en `docs/setup/`.

---

## Bases de datos

Se deben mantener diferenciadas estas bases:

| Base de datos | Uso |
|---|---|
| `medical_cms` | Desarrollo local |
| `medical_cms_test` | Pruebas automatizadas y validación |

Motor: PostgreSQL 17. La conexión se configura mediante variables de entorno y SQLAlchemy con Psycopg 3.

**Reglas de seguridad de datos:**

- Verificar siempre a qué base apunta la configuración antes de ejecutar scripts, pruebas o migraciones.
- Validar los cambios de esquema primero contra `medical_cms_test`.
- No ejecutar operaciones destructivas ni migraciones sobre `medical_cms` sin revisar el estado y contar con autorización explícita.
- No eliminar volúmenes de Docker como método de resolución de problemas.
- No compartir volcados de bases que puedan contener datos personales o clínicos reales. Para soporte y pruebas, utilizar datos ficticios o anonimizados.

---

## Docker y persistencia PostgreSQL

El proyecto utiliza Docker Compose para ejecutar los servicios de PostgreSQL, backend y frontend. En el snapshot revisado, los puertos publicados son:

| Servicio | Puerto local |
|---|---:|
| Backend / FastAPI | `8000` |
| Frontend / Nginx | `8080` |
| PostgreSQL | `5432` |

### Migración del directorio del proyecto

El directorio local fue renombrado de `medical-cms-platform` a `enramio-medical-cms-platform`. Para evitar crear una base vacía o desconectarse del volumen anterior, la configuración de Compose utiliza el volumen externo existente:

```text
medical-cms-platform_postgres_data
```

El contenedor PostgreSQL del proyecto renombrado fue verificado montando ese volumen anterior. También se verificó que PostgreSQL inició correctamente y que existen las bases `medical_cms` y `medical_cms_test`. Esto confirma la continuidad del volumen y la presencia de las bases; no sustituye una verificación funcional de tablas, registros y respaldos.

**No cambiar el nombre, declarar como interno, eliminar ni recrear ese volumen sin un plan de migración y un respaldo verificado.** Antes de modificar `docker-compose.yml`, revisar el volumen efectivo con `docker compose config` y los montajes del contenedor.

Comandos habituales de inspección:

```powershell
docker compose ps -a
docker compose logs --tail=50 postgres
docker compose exec postgres psql -U postgres -d postgres -c "\\l"
docker volume ls
```

No utilizar `docker compose down -v`, `docker volume prune` ni comandos equivalentes que puedan eliminar datos persistentes.

---

## Modelos y dominios presentes en el backend

El repositorio contiene modelos y componentes relacionados con los siguientes dominios. La lista indica presencia en el código, no certifica que todos los flujos estén completos.

- Tenants, clínicas, módulos, planes y módulos habilitados por clínica.
- Usuarios, credenciales y autenticación.
- Roles, permisos y asignaciones de roles.
- Pacientes, contactos, asociaciones paciente-clínica y cobertura/planes de seguro.
- Profesionales, clínicas, especialidades y asociaciones profesionales.
- Agenda y disponibilidad profesional.
- Turnos.
- Historias clínicas, evoluciones, documentos y estudios.
- Prescripciones, ítems de prescripción, medicamentos, principios activos y presentaciones.
- Auditoría, registros del sistema y concesiones/alcances de acceso clínico.

Las reglas de negocio específicas deben revisarse por entidad. No asumir que todas las entidades admiten un CRUD genérico ni eliminación física. Los datos clínicos y las operaciones sensibles requieren trazabilidad, reglas de acceso y conservación adecuadas.

---

## Autenticación y seguridad

### Estado implementado

- Autenticación propia mediante JWT.
- Configuración de algoritmo `HS256`.
- Tiempo de expiración configurado para el access token: 30 minutos.
- Verificación de token y tratamiento de credenciales ausentes, inválidas o expiradas.
- Comprobación de existencia y estado activo del usuario al resolver el usuario autenticado.
- Hash de credenciales mediante Argon2id.
- Rutas y servicios relacionados con autenticación y credenciales.

La clave JWT se configura mediante una variable de entorno obligatoria. Nunca incluir secretos reales en el repositorio, documentación, archivos ZIP o mensajes. Si un secreto real fue incluido en un archivo compartido, debe considerarse expuesto y rotarse.

### Lo que todavía no debe considerarse terminado

Autenticar a un usuario no equivale a autorizar sus operaciones. La autorización fina por permisos, rol y clínica debe completarse y verificarse en las rutas protegidas. No asumir que todos los endpoints están protegidos por el mero hecho de que exista `get_current_user`.

También quedan pendientes la revisión integral de dependencias de autorización, la política de acceso entre clínicas y la respuesta consistente para solicitudes no autenticadas o no autorizadas (401/403, y política definida para recursos de otros tenants).

---

## RBAC multi-clínica: decisión de arquitectura

La decisión adoptada es un **modelo híbrido**:

- Roles globales del sistema, compartidos entre clínicas.
- Roles personalizados, pertenecientes a una clínica concreta.
- Catálogo de permisos global.
- Asignaciones de roles de usuario dentro del contexto de una clínica.

### Modelo `Role`

El modelo actual contempla, además de los campos habituales del rol:

- `is_system`: identifica roles globales del sistema.
- `clinic_id`: permite asociar roles personalizados a una clínica; es nulo para roles globales.

Regla conceptual:

```text
Rol global:       is_system = true  / clinic_id = null
Rol de clínica:   is_system = false / clinic_id = ID de la clínica
```

Los servicios revisados impiden modificar o desactivar roles del sistema y validan el alcance de los roles personalizados.

### `UserClinicRole`

La tabla `user_clinic_roles` relaciona usuario, clínica y rol mediante una clave primaria compuesta:

```text
(user_id, clinic_id, role_id)
```

La asociación exige que el usuario pertenezca a la clínica (`user_clinics`) y que el rol sea global o pertenezca a esa clínica. El servicio revisado contempla validaciones de existencia, estado activo, ámbito y duplicados.

### Tablas y compatibilidad

Se mantienen en el código las asociaciones anteriores `user_roles`, `user_clinics` y `role_permissions`. No eliminarlas ni reemplazarlas sin una decisión y migración explícitas. La coexistencia debe resolverse cuidadosamente durante la implementación de autorización.

### Pendientes críticos de RBAC

1. Corregir y alinear las rutas de roles y permisos con las firmas reales de schemas y services.
2. Definir de dónde se obtiene el contexto de clínica y no confiar en un `clinic_id` arbitrario enviado por el cliente como prueba de autorización.
3. Completar la protección de endpoints con dependencias de autenticación y autorización.
4. Crear el catálogo inicial de permisos y roles globales mediante un proceso reproducible de seed/bootstrap.
5. Añadir pruebas de aislamiento entre clínicas, roles inactivos, duplicados, roles de sistema y permisos insuficientes.
6. Resolver y verificar las migraciones de base de datos correspondientes al modelo híbrido.

**Inconsistencias detectadas en la revisión estática del snapshot:**

- `role_routes.py` utiliza `clinic_id` en operaciones donde el schema o la llamada al service no coinciden con las firmas disponibles.
- `role_permission_routes.py` accede a `clinic_id` aunque el schema de creación revisado no lo declara.
- La migración `420c6cc931ec_add_users_roles_and_permissions.py` crea el esquema RBAC inicial, pero no incorpora `roles.is_system`, `roles.clinic_id` ni la tabla `user_clinic_roles`.
- No se identificó una migración posterior que cubra esos cambios del modelo híbrido.

Estos puntos requieren corregirse y verificarse antes de considerar operativo el RBAC. No ejecutar una migración improvisada sobre la base de desarrollo.

---

## Migraciones Alembic

Alembic está incorporado y existen migraciones para distintos dominios. La migración `420c6cc931ec_add_users_roles_and_permissions.py` corresponde al bloque inicial de usuarios, roles, permisos y asociaciones previas.

El código actual contiene cambios posteriores en modelos RBAC que todavía deben reconciliarse con el historial de migraciones. Antes de crear o aplicar una migración:

1. Revisar `alembic current` y `alembic heads`.
2. Revisar el esquema real de `medical_cms` y `medical_cms_test`.
3. Comparar los modelos SQLAlchemy con las migraciones existentes.
4. Diseñar la migración faltante sin perder ni recrear datos.
5. Aplicar y validar primero en `medical_cms_test`.
6. Documentar el resultado antes de tocar la base de desarrollo.

No utilizar `Base.metadata.create_all()` como sustituto de las migraciones versionadas en un entorno que ya tiene datos.

---

## Pruebas automatizadas

El repositorio contiene pruebas para autenticación, JWT, credenciales, manejo global de excepciones, auditoría, clínicas, pacientes, asociaciones paciente-clínica, tenants y algunos servicios de medicamentos/prescripciones.

En el snapshot revisado no se encontraron módulos de pruebas específicos de RBAC. La existencia de los archivos de prueba no implica que la suite haya sido ejecutada recientemente ni que esté pasando.

Antes de continuar, ejecutar las pruebas de forma controlada contra `medical_cms_test` y registrar el resultado. Nunca apuntar accidentalmente la suite a la base de desarrollo.

---

## Documentación del proyecto

La documentación se organiza dentro de `docs/`:

```text
docs/
├── architecture/
├── decisions/
├── history/
├── learning/
├── product/
├── project-management/
├── roadmap/
├── setup/
├── sprints/
├── technical-journal/
├── glossary.md
├── project-history.md
└── README.md
```

El historial técnico de continuidad se conserva en `docs/history/HANDOFF_completo_actualizado.md`. El diario técnico se encuentra en `docs/technical-journal/`.

Cuando se cierre un bloque de trabajo, documentar contexto, objetivo, decisiones, archivos afectados, cambios, comandos, pruebas, resultados, errores, soluciones, estado y siguiente paso. Mantener sincronizados README, roadmap, historial y diario técnico.

---

## Estado de componentes y trabajo pendiente

| Área | Estado observado | Próximo trabajo |
|---|---|---|
| Docker / Compose | Contenedores reconstruidos y servicios iniciados en el entorno revisado | Mantener el volumen PostgreSQL existente y documentar respaldos/restauración |
| PostgreSQL | Bases `medical_cms` y `medical_cms_test` visibles | Verificar tablas, registros y respaldos; preservar separación desarrollo/pruebas |
| FastAPI | Aplicación inicia y Swagger fue accesible en la verificación del entorno | Continuar pruebas de integración |
| SQLAlchemy / modelos | Amplio conjunto de modelos presente | Revisar relaciones, restricciones y coherencia con migraciones |
| Alembic | Migraciones existentes | Reconciliar cambios recientes de RBAC y verificar ambas bases |
| JWT | Implementación presente | Revisar integración de seguridad en todas las rutas |
| Argon2id | Hash de credenciales presente | Mantener pruebas y revisar ciclo de credenciales |
| RBAC híbrido | Modelos, schemas, repositories, services y routes presentes parcialmente | Corregir contratos, seed, autorización, migración y pruebas |
| Catálogo de roles/permisos | No se encontró seed/bootstrap en el snapshot | Diseñar catálogo global reproducible |
| Autorización por clínica | No debe considerarse terminada | Resolver contexto de clínica y aislamiento multi-tenant |
| Pacientes | Modelos, capas y rutas presentes | Validar flujo integral y permisos |
| Agenda y turnos | Modelos y componentes presentes | Completar reglas y pruebas de disponibilidad/solapamiento |
| Historia clínica | Modelos y componentes presentes | Completar flujo, permisos y auditoría |
| Auditoría | Modelos, rutas y pruebas presentes | Verificar cobertura de operaciones sensibles |
| Frontend | Fuera del foco actual | Abordar luego de consolidar backend MVP |
| Finanzas, inventario e integraciones | Etapas futuras | Priorizar según roadmap y alcance MVP |

---

## Próxima secuencia técnica recomendada

1. Revisar y corregir `role_routes.py` y `role_permission_routes.py` en función de los contratos reales de schemas y services.
2. Definir el origen confiable del contexto de clínica y las reglas de acceso multi-clínica.
3. Revisar sistemáticamente los routers y aplicar autenticación y autorización donde corresponda.
4. Comparar modelos, migraciones y esquema real; preparar la migración RBAC faltante y validarla primero en `medical_cms_test`.
5. Diseñar el seed/bootstrap del catálogo global de permisos y roles.
6. Incorporar pruebas RBAC y de aislamiento entre clínicas.
7. Ejecutar la suite de pruebas y registrar resultados.
8. Actualizar documentación y realizar commit/push cuando el bloque esté revisado.
9. Continuar con los pendientes del MVP: relaciones, agenda dinámica, pacientes, notas clínicas, auditoría y pruebas.

---

## Metodología de trabajo

El usuario implementa personalmente el código. El acompañamiento técnico sigue este flujo:

1. Explicar el diseño, la responsabilidad de cada capa y las reglas necesarias.
2. Indicar los cambios puntuales y los archivos involucrados.
3. El usuario implementa los cambios.
4. Revisar el código compartido y proponer correcciones concretas.
5. Ejecutar pruebas y verificar el comportamiento.
6. Documentar el bloque.
7. Revisar Git, preparar commit y push.

No entregar archivos completos resueltos ni grandes bloques de código salvo que el usuario lo solicite expresamente. No asumir que una propuesta fue implementada hasta revisar el código o la confirmación del usuario.

---

## Git y seguridad del repositorio

- Rama de trabajo: `develop`.
- Rama estable prevista: `main`.
- Último commit del snapshot: `a9bba0f` — `chore(infra): migrar entorno Docker y preservar datos de PostgreSQL`.
- El repositorio es privado y el software se considera propietario.

Antes de cerrar un bloque, revisar:

```powershell
git status
git diff --check
git diff
```

No incluir en commits ni archivos compartidos:

- `.env` ni secretos.
- `.venv` ni entornos virtuales.
- Dumps de bases de datos con información real o sensible.
- Cachés, archivos temporales o artefactos locales innecesarios.

El ZIP de snapshot revisado contenía `backend/.env`, `backend/medical_cms_backup.dump`, `.venv` y `.git`. No se reprodujeron los valores del `.env` ni el contenido del dump. Si el `.env` contenía un secreto real o reutilizado, rotarlo. Si el dump contiene datos reales de pacientes, no volver a compartirlo sin anonimización. Para próximos ZIP, excluir esos elementos y adjuntar únicamente el código y la documentación necesarios.

---

## Criterio de finalización de un bloque

Un bloque no se considera terminado solo porque el código esté escrito. Debe verificarse, según corresponda:

- Contratos coherentes entre route, schema, service, repository y model.
- Reglas de negocio y límites multi-clínica.
- Migración revisada y aplicada en la base de pruebas.
- Pruebas automatizadas y resultado registrado.
- Verificación manual de endpoints cuando corresponda.
- Documentación actualizada.
- Diff revisado, commit y push realizados por el usuario.



---

# Referencia funcional y de dominio

Esta sección conserva el nivel de detalle del README anterior sobre las entidades principales, relaciones, patrones de schemas, estructura y módulos previstos. Debe leerse como **referencia de dominio y diseño**, no como certificación de que cada flujo esté completo o probado. Para conocer el estado real de implementación, prevalecen las secciones de estado del snapshot y de componentes de este documento.

## Entidades principales del dominio

## Clinic

Representa una clínica o centro médico.

Relaciones actuales:

- Profesionales.
- Pacientes.
- Especialidades.
- Turnos.
- Disponibilidad profesional.
- Usuarios mediante relación muchos-a-muchos.

Tabla:

```text
clinics
```

---

## Patient

Representa a un paciente.

Datos principales:

- Nombre.
- Apellido.
- Fecha de nacimiento.
- DNI.
- Email.
- Teléfono.
- Dirección.
- Obra social / seguro.

Relaciones actuales:

- Clínicas.
- Turnos.
- Usuario asociado opcionalmente.

Tabla:

```text
patients
```

La asociación con `User` utiliza `user_id` nullable y único, permitiendo que un paciente exista sin una cuenta de acceso.

---

## Professional

Representa a un profesional de la salud.

Datos principales:

- Nombre.
- Apellido.
- Género.
- Fecha de nacimiento.
- Teléfono.
- Email.
- Matrícula / credential.
- Vencimiento de matrícula.
- DNI.
- Dirección.
- Institución médica.
- Obra social / seguro de trabajo.

Relaciones actuales:

- Clínicas.
- Especialidades.
- Turnos.
- Disponibilidad.
- Usuario asociado opcionalmente.

Tabla:

```text
professionals
```

La asociación con `User` utiliza `user_id` nullable y único.

---

## Specialty

Representa una especialidad médica.

Datos principales:

- Nombre oficial.
- Nombre alternativo.
- Descripción.
- Código SNOMED.
- Ejercicio profesional.

Relaciones:

- Clínicas.
- Profesionales.
- Turnos.
- Disponibilidad.

Tabla:

```text
specialties
```

---

## Appointment

Representa un turno médico.

Incluye actualmente:

- Código de reserva.
- Fecha.
- Hora.
- Duración.
- Modalidad.
- Estado.
- Motivo de consulta.
- Motivo de cancelación.
- Importe abonado.
- Estado del pago.
- Clínica.
- Paciente.
- Profesional.
- Especialidad.
- Disponibilidad asociada.

Tabla:

```text
appointments
```

---

## ScheduleAvailability

Representa la disponibilidad de un profesional para una clínica y especialidad.

Incluye:

- Día de la semana.
- Hora de inicio.
- Hora de finalización.
- Duración de consulta.
- Vigencia.
- Estado de actividad.
- Profesional.
- Clínica.
- Especialidad.

Tabla:

```text
schedule_availability
```

---

## Relaciones principales del modelo

# Relaciones principales

El modelo actual contempla, entre otras, las siguientes relaciones:

```text
Clinic N ─── N Professional
Clinic N ─── N Patient
Clinic N ─── N Specialty
Clinic N ─── N User

Professional N ─── N Specialty

Professional 1 ─── N ScheduleAvailability
Clinic       1 ─── N ScheduleAvailability
Specialty    1 ─── N ScheduleAvailability

Clinic       1 ─── N Appointment
Patient      1 ─── N Appointment
Professional 1 ─── N Appointment
Specialty    1 ─── N Appointment
ScheduleAvailability 1 ─── N Appointment

User 1 ─── 0..1 Professional
User 1 ─── 0..1 Patient

User N ─── N Role
Role N ─── N Permission
```

Las relaciones y cardinalidades fueron revisadas antes de continuar con la implementación de las capas superiores.

---

## Schemas y patrones de validación

# Schemas

Definen la estructura de entrada y salida de datos mediante Pydantic.

### Services

Contendrán la lógica de negocio.

##

## Estructura general del repositorio

La estructura concreta puede evolucionar. El siguiente esquema representa la organización lógica prevista y no debe interpretarse como un inventario exacto de todos los archivos actuales.

# Estructura del repositorio

La estructura general del proyecto contempla:

```text
medical-cms-platform/

├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── config/
│   │   ├── core/
│   │   ├── database/
│   │   ├── dependencies/
│   │   ├── middleware/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── security/
│   │   ├── services/
│   │   └── utils/
│   │
│   ├── alembic/
│   │   └── versions/
│   │
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│
├── docs/
│   ├── architecture/
│   ├── decisions/
│   ├── history/
│   ├── learning/
│   ├── product/
│   ├── roadmap/
│   └── technical-journal/
│
├── .github/
│
├── README.md
├── CHANGELOG.md
├── CONTRIBUTING.md
└── docker-compose.yml
```

La estructura puede evolucionar durante el desarrollo, pero se mantiene el principio de separación de responsabilidades.

---

## Módulos funcionales previstos

# Próximos módulos funcionales

Una vez consolidada la arquitectura base, se prevé avanzar progresivamente hacia:

## Gestión de usuarios

- Registro.
- Inicio de sesión.
- Gestión de cuentas.
- Roles.
- Permisos.
- Acceso por clínica.

## Gestión de pacientes

- Alta y actualización.
- Información clínica.
- Historial.
- Asociación con centros.

## Agenda

- Disponibilidad.
- Reservas.
- Reprogramaciones.
- Cancelaciones.
- Agenda por profesional.
- Agenda por clínica.

## Historia clínica

- Evolución clínica.
- Antecedentes.
- Registros por especialidad.
- Formularios específicos.

## Finanzas

- Pagos.
- Ingresos.
- Gastos.
- Reportes.

## Inventario

- Insumos.
- Stock.
- Proveedores.
- Movimientos.

## Integraciones

- Correo electrónico.
- WhatsApp Business.
- Pasarelas de pago.
- APIs externas.

---

## Principios de desarrollo

# Principios del proyecto

El desarrollo mantiene los siguientes principios:

1. **Separación de responsabilidades.**
2. **Modelado explícito de relaciones.**
3. **Migraciones controladas mediante Alembic.**
4. **Validación mediante Pydantic.**
5. **Lógica de negocio en Services.**
6. **Acceso a datos en Repositories.**
7. **API desacoplada de la persistencia.**
8. **Seguridad como parte de la arquitectura.**
9. **Documentación continua.**
10. **Cambios pequeños y verificables.**
11. **No incorporar tecnologías innecesarias sin evaluación previa.**
12. **Mantener el código comprensible y mantenible.**

---
