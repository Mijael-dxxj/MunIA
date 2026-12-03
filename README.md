# MunIA — Gestión Municipal Inteligente

**MunIA** es una plataforma web de gestión municipal diseñada para centralizar la información de ciudadanos, organizar el seguimiento de trámites y facilitar el trabajo administrativo mediante herramientas de análisis y automatización.

La solución reúne en un solo entorno la gestión de ciudadanos, trámites y documentos, el seguimiento de estados, las notificaciones asociadas a los trámites y la generación de reportes. Además, incorpora componentes de aprendizaje automático que sirven como apoyo para clasificar prioridades y comparar currículums con perfiles requeridos.

> MunIA está desarrollado como prototipo académico funcional. Sus resultados de Machine Learning son herramientas de apoyo y requieren revisión humana.

## ¿Qué ofrece MunIA?

- **Gestión de ciudadanos:** registro, consulta, actualización y eliminación de información ciudadana.
- **Gestión de trámites:** registro y seguimiento de solicitudes, estados, prioridades y datos asociados al ciudadano.
- **Gestión documental:** carga, consulta y eliminación de documentos PDF vinculados a un trámite.
- **Notificaciones:** avisos persistentes cuando se registra un trámite o cambia su estado, con opciones para consultar y marcar notificaciones como leídas.
- **Clasificación de prioridades:** modelo Random Forest que estima una categoría de prioridad a partir de características operativas del trámite.
- **Análisis de currículums:** extracción de texto de archivos PDF, detección de habilidades y comparación textual con un perfil mediante TF-IDF y similitud de coseno.
- **Dashboard y reportes:** indicadores generales y resúmenes de la información registrada.
- **Gestión de cuenta:** inicio de sesión, actualización del perfil y cambio de contraseña.

## Una plataforma, módulos conectados

MunIA está organizado en tres componentes principales:

| Componente | Tecnología | Responsabilidad |
|---|---|---|
| Frontend | Vue 3, Vite, JavaScript, Tailwind CSS y Axios | Interfaz de usuario, navegación y consumo de la API. |
| Backend | Python y FastAPI | Reglas de negocio, endpoints, validaciones, autenticación y procesamiento. |
| Base de datos | PostgreSQL y SQLAlchemy | Persistencia de usuarios, ciudadanos, trámites, documentos y notificaciones. |

Los componentes de análisis utilizan **scikit-learn, pandas y NumPy**. La extracción de texto de currículums PDF utiliza **pypdf**.

## Funcionalidades de análisis inteligente

### Clasificación de prioridad de trámites

MunIA incorpora un clasificador Random Forest que considera variables como días de espera, urgencia, integridad de documentos y tipo crítico. El prototipo se entrena con datos sintéticos generados mediante reglas definidas en el código. Por ello, su clasificación es orientativa y debe ser revisada por el personal responsable; no reemplaza la evaluación administrativa.

### Comparación de currículums

El módulo recibe un perfil requerido y archivos PDF, extrae el texto disponible, identifica habilidades conocidas y calcula similitud textual mediante TF-IDF y similitud de coseno. El porcentaje representa coincidencia entre textos: **no es una probabilidad de contratación ni una evaluación definitiva de idoneidad**. Los PDF escaneados que requieren OCR no se procesan mediante este flujo.

## Seguridad y manejo de información

- Autenticación de usuarios mediante tokens JWT.
- Contraseñas almacenadas mediante hash con bcrypt.
- Protección de endpoints mediante validación del usuario autenticado.
- Variables de configuración y credenciales suministradas mediante variables de entorno.
- Validación de datos de entrada y de archivos PDF recibidos.

Las medidas descritas corresponden a las implementaciones del proyecto; antes de un despliegue real se deben revisar las políticas de acceso, configuración de producción, copias de seguridad, protección de datos y controles operativos de la entidad.

## Arquitectura del proyecto

```text
MunIA/
├── backend/
│   ├── app/
│   │   ├── api/          # Endpoints de los módulos
│   │   ├── ml/           # Clasificación de prioridades
│   │   ├── models/       # Modelos SQLAlchemy
│   │   ├── schemas/      # Esquemas y validaciones Pydantic
│   │   ├── storage/      # Archivos almacenados por la aplicación
│   │   ├── database.py   # Conexión y sesiones de PostgreSQL
│   │   ├── main.py       # Aplicación FastAPI
│   │   └── security.py   # Funciones de seguridad
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── public/
    ├── src/
    │   ├── components/   # Vistas y componentes Vue
    │   ├── services/     # Comunicación con la API
    │   ├── App.vue
    │   └── main.js
    ├── package.json
    └── vite.config.js
```

## Requisitos

- Python 3.10 o compatible con las dependencias del backend.
- Node.js y npm.
- PostgreSQL.
- Git.

## Configuración local

### 1. Clonar el repositorio

```bash
git clone <URL_DEL_REPOSITORIO>
cd MunIA
```

### 2. Configurar el backend

```bash
cd backend
python -m venv venv
```

Activar el entorno virtual:

**Windows PowerShell**
```powershell
.\venv\Scripts\Activate.ps1
```

Instalar dependencias:

```bash
python -m pip install -r requirements.txt
```

Crear un archivo `backend/.env` con las variables de conexión y seguridad:

```env
POSTGRES_USER=tu_usuario
POSTGRES_PASSWORD=tu_contrasena
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=munia_db

AUTH_SECRET_KEY=coloca_una_clave_secreta_larga_y_aleatoria
```

Crear previamente la base de datos `munia_db` en PostgreSQL. No publiques el archivo `.env` ni compartas sus valores.

Iniciar la API desde la carpeta `backend`:

```bash
python -m uvicorn app.main:app --reload
```

Documentación interactiva de la API:

- http://127.0.0.1:8000/docs

### 3. Configurar el frontend

En otra terminal:

```bash
cd frontend
npm install
npm run dev
```

Abrir la aplicación:

- http://localhost:5173

El cliente HTTP del frontend debe apuntar a la URL de la API correspondiente al entorno en el que se ejecute la aplicación. Para producción, configura una URL pública del backend en lugar de `127.0.0.1`.

## Despliegue

El proyecto separa frontend, backend y base de datos, por lo que cada componente debe contar con su configuración de despliegue:

- **Frontend:** plataforma compatible con aplicaciones Vite/Vue.
- **Backend:** servicio compatible con Python y FastAPI.
- **Base de datos:** instancia PostgreSQL accesible desde el backend.

En el entorno de producción se deben configurar las variables de entorno en el proveedor de hosting. No se deben subir archivos `.env`, contraseñas, claves JWT ni otros secretos al repositorio.

## Alcance actual

MunIA cuenta con módulos funcionales para gestión de ciudadanos, trámites, documentos, autenticación, notificaciones, clasificación de prioridades, análisis de currículums y reportes. La opción visual **MunIA Intelligence** se encuentra anunciada como próxima funcionalidad y no representa un asistente generativo implementado en esta versión.

## Propósito

MunIA busca ofrecer una base tecnológica para modernizar procesos municipales, mejorar la organización de la información y facilitar el seguimiento de solicitudes. Su enfoque modular permite ampliar las funcionalidades conforme se definan los procedimientos, requisitos y necesidades de cada entidad.

---

**MunIA — Gestión Municipal Inteligente**  
*Centraliza la gestión. Facilita el seguimiento. Apoya mejores decisiones.*
