
from io import BytesIO
import re
import unicodedata

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, Depends
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.api.auth import obtener_usuario_actual

router = APIRouter(prefix="/cv", tags=["Selección de CV"], dependencies=[Depends(obtener_usuario_actual)])

MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_FILES = 10

HABILIDADES_CONOCIDAS = [
    "Python",
    "Java",
    "JavaScript",
    "TypeScript",
    "PHP",
    "C++",
    "C#",
    "SQL",
    "PostgreSQL",
    "MySQL",
    "MongoDB",
    "Excel",
    "Word",
    "Power BI",
    "Machine Learning",
    "Inteligencia artificial",
    "Análisis de datos",
    "FastAPI",
    "Django",
    "Laravel",
    "Vue",
    "React",
    "Node.js",
    "Git",
    "Docker",
    "Administración",
    "Contabilidad",
    "Derecho",
    "Ingeniería de software",
    "Gestión documental",
    "Atención al ciudadano",
    "Recursos humanos",
    "Comunicación",
    "Trabajo en equipo",
    "Liderazgo",
]


def normalizar_texto(texto: str) -> str:
    texto = texto.lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        caracter
        for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )
    return texto


def extraer_habilidades(texto: str) -> list[str]:
    texto_normalizado = normalizar_texto(texto)
    encontradas = []

    for habilidad in HABILIDADES_CONOCIDAS:
        habilidad_normalizada = normalizar_texto(habilidad)

        patron = (
            r"(?<![a-z0-9])"
            + re.escape(habilidad_normalizada)
            + r"(?![a-z0-9])"
        )

        if re.search(patron, texto_normalizado):
            encontradas.append(habilidad)

    return encontradas


async def extraer_texto_pdf(archivo: UploadFile) -> str:
    nombre = archivo.filename or "curriculum.pdf"

    if not nombre.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail=f"El archivo {nombre} no tiene extensión PDF."
        )

    contenido = await archivo.read()

    if not contenido:
        raise HTTPException(
            status_code=400,
            detail=f"El archivo {nombre} está vacío."
        )

    if len(contenido) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"El archivo {nombre} supera el límite de 10 MB."
        )

    if not contenido.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail=f"El archivo {nombre} no contiene una firma PDF válida."
        )

    try:
        lector = PdfReader(BytesIO(contenido))

        if lector.is_encrypted:
            raise HTTPException(
                status_code=400,
                detail=f"El archivo {nombre} está protegido con contraseña."
            )

        paginas = []

        for pagina in lector.pages:
            paginas.append(pagina.extract_text() or "")

        texto = "\n".join(paginas).strip()

        if len(texto) < 30:
            raise HTTPException(
                status_code=422,
                detail=(
                    f"No se pudo extraer suficiente texto de {nombre}. "
                    "Puede ser un PDF escaneado; se necesita OCR."
                )
            )

        return texto

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=422,
            detail=f"No se pudo leer el PDF {nombre}."
        )


@router.post("/analizar")
async def analizar_curriculos(
    perfil: str = Form(...),
    archivos: list[UploadFile] = File(...)
):
    perfil = perfil.strip()

    if len(perfil) < 10:
        raise HTTPException(
            status_code=400,
            detail="Describe el perfil requerido con al menos 10 caracteres."
        )

    if not archivos:
        raise HTTPException(
            status_code=400,
            detail="Debes adjuntar al menos un currículum PDF."
        )

    if len(archivos) > MAX_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Solo puedes analizar hasta {MAX_FILES} CV por solicitud."
        )

    candidatos = []

    for archivo in archivos:
        texto = await extraer_texto_pdf(archivo)

        candidatos.append({
            "nombre_archivo": archivo.filename or "curriculum.pdf",
            "texto": texto,
            "habilidades": extraer_habilidades(texto),
        })

    documentos = [perfil] + [
        candidato["texto"] for candidato in candidatos
    ]

    try:
        vectorizador = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=5000,
            sublinear_tf=True
        )

        matriz = vectorizador.fit_transform(documentos)
        similitudes = cosine_similarity(
            matriz[0:1],
            matriz[1:]
        )[0]

    except ValueError:
        similitudes = [0.0] * len(candidatos)

    resultados = []

    for indice, candidato in enumerate(candidatos):
        puntaje = round(float(similitudes[indice]) * 100, 2)

        if puntaje >= 50:
            nivel = "Alta compatibilidad"
        elif puntaje >= 25:
            nivel = "Compatibilidad media"
        else:
            nivel = "Baja compatibilidad"

        resultados.append({
            "nombre_archivo": candidato["nombre_archivo"],
            "puntaje": puntaje,
            "nivel": nivel,
            "habilidades_detectadas": candidato["habilidades"],
            "caracteres_extraidos": len(candidato["texto"]),
        })

    resultados.sort(
        key=lambda candidato: candidato["puntaje"],
        reverse=True
    )

    return {
        "mensaje": "Análisis de currículos completado.",
        "total_analizados": len(resultados),
        "metodo": "TF-IDF y similitud de coseno",
        "resultados": resultados,
        "advertencia": (
            "Los puntajes son estimaciones de similitud textual, "
            "no probabilidades de contratación ni medidas de idoneidad. "
            "La evaluación final debe realizarla una persona."
        )
    }
