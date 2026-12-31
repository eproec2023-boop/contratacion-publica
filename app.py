import base64
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile
import streamlit as st

st.set_page_config(
    page_title="Contratación Pública | E-PRO",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent
NORMATIVA_VIGENTE = BASE_DIR / "data" / "normativa" / "vigente"
NORMATIVA_HIST = BASE_DIR / "data" / "normativa" / "historico"
CPC_DIR = BASE_DIR / "data" / "cpc"
CPC_HIST = CPC_DIR / "historico"
PLANTILLAS_DIR = BASE_DIR / "data" / "plantillas"
MODELOS_DOC_DIR = BASE_DIR / "data" / "modelos_documentos"
PROYECTOS_DIR = BASE_DIR / "data" / "proyectos"
EXPEDIENTES_DIR = BASE_DIR / "data" / "expedientes"
BRANDING_DIR = BASE_DIR / "data" / "branding"

for d in (
    NORMATIVA_VIGENTE,
    NORMATIVA_HIST,
    CPC_DIR,
    CPC_HIST,
    PLANTILLAS_DIR,
    MODELOS_DOC_DIR,
    PROYECTOS_DIR,
    EXPEDIENTES_DIR,
    BRANDING_DIR,
):
    d.mkdir(parents=True, exist_ok=True)

CPC_STORE = CPC_DIR / "catalogo_cpc.json"
MODELOS_META_STORE = MODELOS_DOC_DIR / "modelos_meta.json"
LOGO_EPRO_PATH = BRANDING_DIR / "epro_logo.png"
IMG_INSTITUCIONAL_PATH = BRANDING_DIR / "imagen_institucional.png"

TIPOS_CONTRATACION = ["Bien", "Servicio", "Obra", "Consultoría"]

TIPOS_MODELO_DOCUMENTO = [
    "Informe de necesidad",
    "Términos de referencia / Especificaciones técnicas",
    "Certificación de verificación de CATE",
    "Proyecto de Orden de compra correspondencia (Excel)",
    "Estudio de mercado",
    "Solicitud de certificación PAP",
    "Solicitud de certificación presupuestaria",
    "Orden de Compra y/o Contrato",
    "Designación de administrador de Orden de Compra y/o Contrato",
    "Entrega de expediente de contratación",
]

CPC_BASE_EJEMPLO = [
    {"codigo": "452100000", "descripcion": "Obras de construcción de edificios"},
    {"codigo": "482110011", "descripcion": "Equipos de cómputo y estaciones de trabajo"},
    {"codigo": "482200012", "descripcion": "Suministros de oficina y papelería"},
    {"codigo": "621110011", "descripcion": "Servicios de limpieza y mantenimiento de instalaciones"},
    {"codigo": "831110011", "descripcion": "Servicios de consultoría administrativa y financiera"},
]

PROCESOS_RGLOSNCP = {
    "1. Régimen Común - a) Consultoría": [
        "Memorando de solicitud de necesidad y anexos",
        "TDR / Especificaciones técnicas",
        "Certificación PAP / PAC / Presupuestaria",
        "Memorando de solicitud de inicio",
        "Resolución de inicio y pliegos",
        "Actas e informes (preguntas, calificación, negociación, recomendación)",
        "Resolución de adjudicación / desierto / cancelación",
        "Contrato y memorandos de designación / entrega de expediente",
    ],
    "1. Régimen Común - b) Catálogo Electrónico y modalidades (3.5-DA-P02)": [
        "1. Informe de necesidad + anexos (mantenimiento, stock, técnico, eSByE)",
        "2. Memo/correo solicitud verificación Catálogo Electrónico",
        "3. Memo/correo respuesta certificación + simulación SOCE",
        "4. TDR / Especificaciones técnicas (elaborado, revisado, aprobado)",
        "5. Memo solicitud / certificación PAP",
        "6. Memo solicitud / certificación PAC (o reforma)",
        "7. Memo solicitud / aval (inversión o grupo 84, si aplica)",
        "8. Memo solicitud / certificación presupuestaria",
        "9. Solicitud / respuesta análisis de riesgo (si aplica)",
        "10. Memo solicitud de inicio y proyecto de Resolución de Inicio",
        "11. Orden de compra (generación y suscripción)",
        "12. Memo designación de Administrador de Orden de Compra",
        "13. Memo entrega de expediente",
    ],
    "1. Régimen Común - c) Subasta Inversa Electrónica y modalidades": [
        "Informe de necesidad y verificación de catálogo",
        "Estudio de mercado y especificaciones técnicas",
        "Certificaciones CATE / PAP / PAC / Presupuestaria",
        "Memorando de inicio, pliegos y Resolución de Inicio",
        "Actas (preguntas, convalidación, calificación, puja/negociación)",
        "Resolución de adjudicación / desierto / cancelación",
        "Contrato y memorandos de designación / entrega de expediente",
    ],
    "1. Régimen Común - d) Licitación y modalidades": [
        "Informe de necesidad, estudios y pliegos",
        "Certificaciones PAP / PAC / Presupuestaria / Pertinencia (si aplica)",
        "Resolución de inicio y comisión técnica",
        "Actas de etapa precontractual y recomendación",
        "Resolución de adjudicación / desierto / cancelación",
        "Contrato, garantías y memorandos de designación / entrega",
    ],
    "1. Régimen Común - e) Ínfima Cuantía (3.5-DA-P03)": [
        "1. Informe de necesidad + respaldos",
        "2. Solicitud / respuesta verificación Catálogo Electrónico",
        "3. TDR / Especificaciones técnicas",
        "4. Memo solicitud / autorización publicación NIC",
        "5. Notificación NIC, recepción y razón de proformas",
        "6. Estudio de mercado (RUC, contribuyente, mejor costo)",
        "7. Certificaciones PAP / PAC / Aval (si aplica) / Presupuestaria",
        "8. Análisis de riesgo (si aplica)",
        "9. Memo solicitud / autorización de inicio",
        "10. Control de Ínfima e inhabilidades/garantías",
        "11. Orden de compra",
        "12. Memo designación de Administrador de Orden de Compra/Contrato",
        "13. Memo entrega de expediente",
    ],
    "1. Régimen Común - f) Feria Inclusiva": [
        "Informe de necesidad, estudios y catálogo inclusivo",
        "Certificaciones PAP / PAC / Presupuestaria",
        "Resolución de inicio y pliegos",
        "Actas de calificación, puja/puja inclusiva y recomendación",
        "Resolución de adjudicación y contrato / entrega de expediente",
    ],
    "2. Régimen Especial (casos aplicables)": [
        "Informe de necesidad y justificación de régimen especial",
        "Estudio de mercado y TDR / Especificaciones técnicas",
        "Certificaciones PAP / PAC / Presupuestaria",
        "Resolución de inicio y invitación/oferta",
        "Acta de negociación / recomendación",
        "Resolución de adjudicación, contrato y designaciones",
    ],
    "3. Procedimientos Especiales - a) Compras Corporativas": [
        "Informe consolidado de necesidad y acuerdos",
        "Certificaciones y asignación presupuestaria",
        "Resolución / documento de adhesión y adjudicación",
        "Órdenes de compra / contratos y administración",
    ],
    "3. Procedimientos Especiales - b) Contratación Integral por Precio Fijo": [
        "Estudios base, TDR/especificaciones y presupuesto",
        "Certificaciones y resolución de inicio",
        "Actas precontractuales, adjudicación y contrato",
    ],
    "3. Procedimientos Especiales - c) Situación de Emergencia": [
        "Informe técnico de emergencia y declaratoria",
        "Certificaciones / respaldos presupuestarios",
        "Contrataciones directas, actas y informe de cierre",
    ],
    "3. Procedimientos Especiales - d) Arrendamiento de bienes inmuebles y muebles": [
        "Informe de necesidad, avalúo/estudio de mercado y canon",
        "Certificaciones PAP / PAC / Presupuestaria",
        "Resolución / contrato de arrendamiento y designación",
    ],
    "3. Procedimientos Especiales - e) Licitación de seguros": [
        "Informe técnico de coberturas y siniestralidad",
        "Certificaciones y pliegos de seguros",
        "Actas, adjudicación, póliza/contrato y administración",
    ],
    "3. Procedimientos Especiales - f) Combustibles para vehículos": [
        "Informe de consumos, flota y cupos",
        "Certificaciones y modalidad aplicable",
        "Orden/contrato, control de despachos y liquidación",
    ],
    "3. Procedimientos Especiales - g) Pasajes aéreos nacionales e internacionales": [
        "Solicitud/autorización de viaje y objeto",
        "Certificación presupuestaria y cotización/emisión",
        "Soporte de emisión, liquidación y expediente",
    ],
}

ESTILOS_EPRO = """
<style>
    :root {
        --epro-orange: #E86A17;
        --epro-orange-dark: #C8530A;
        --epro-charcoal: #262930;
        --epro-slate: #5C626E;
        --epro-surface: #FFFFFF;
        --epro-bg: #F4F5F7;
        --epro-border: #E2E6EC;
    }
    .stApp {
        background: linear-gradient(180deg, #F6F7F9 0%, #ECEFF3 100%);
        color: var(--epro-charcoal);
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1E2128 0%, #2B2F38 100%);
        border-right: 3px solid var(--epro-orange);
    }
    [data-testid="stSidebar"] * {
        color: #F3F4F6 !important;
    }
    [data-testid="stSidebar"] .stTextInput input {
        background-color: #363B46 !important;
        color: #FFFFFF !important;
        border: 1px solid #525866 !important;
    }
    .epro-hero {
        background: linear-gradient(125deg, #1E2128 0%, #2D323C 58%, #E86A17 165%);
        border-radius: 16px;
        padding: 20px 26px;
        color: #FFFFFF;
        border: 1px solid rgba(255,255,255,0.08);
        box-shadow: 0 10px 28px rgba(30, 33, 40, 0.14);
        margin-bottom: 18px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 18px;
    }
    .epro-hero-title {
        font-size: 1.55rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin: 0;
        color: #FFFFFF;
    }
    .epro-hero-sub {
        font-size: 0.92rem;
        color: #D5D9E2;
        margin: 4px 0 0 0;
    }
    .epro-badge {
        display: inline-block;
        background: rgba(232, 106, 23, 0.22);
        border: 1px solid rgba(255, 162, 92, 0.55);
        color: #FFD2B3;
        font-size: 0.76rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 999px;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .epro-card {
        background: var(--epro-surface);
        border: 1px solid var(--epro-border);
        border-top: 4px solid var(--epro-orange);
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 14px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    }
    .epro-doc-preview {
        background: #FFFFFF;
        border: 1px solid #D6DCE5;
        border-radius: 12px;
        padding: 26px 30px;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
        color: #1F2937;
    }
    .epro-doc-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-bottom: 3px solid #E86A17;
        padding-bottom: 14px;
        margin-bottom: 18px;
        gap: 16px;
    }
    .epro-doc-header img {
        max-height: 68px;
        max-width: 220px;
        object-fit: contain;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #E86A17 0%, #C8530A 100%);
        border: none;
        color: #FFFFFF;
        font-weight: 700;
        border-radius: 8px;
    }
    .stButton > button {
        border-radius: 8px;
    }
</style>
"""


def _slug_tipo(tipo: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", (tipo or "bien").lower()).strip("_")


def encontrar_logo_epro() -> Path | None:
    candidatos = [
        LOGO_EPRO_PATH,
        BASE_DIR / "epro_logo.png",
        BASE_DIR / "logo_epro.png",
        BASE_DIR / "assets" / "epro_logo.png",
    ]
    for p in candidatos:
        if p.exists() and p.is_file():
            return p
    return None


def imagen_a_data_uri(path: Path | None) -> str:
    if path is None or not path.exists():
        return ""
    ext = path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext or 'png'}"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _sanear_para_json(valor):
    if valor is None or isinstance(valor, (bool, int, float, str)):
        return valor
    if isinstance(valor, dict):
        return {str(k): _sanear_para_json(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple, set)):
        return [_sanear_para_json(v) for v in valor]
    if hasattr(valor, "name") and hasattr(valor, "getvalue"):
        return f"[UploadedFile:{getattr(valor, 'name', 'archivo')}]"
    return str(valor)


def cargar_catalogo_cpc() -> list[dict]:
    if not CPC_STORE.exists():
        CPC_STORE.write_text(json.dumps(CPC_BASE_EJEMPLO, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        data = json.loads(CPC_STORE.read_text(encoding="utf-8"))
        if isinstance(data, list) and data:
            return [
                {
                    "codigo": str(c.get("codigo", "")).strip(),
                    "descripcion": str(c.get("descripcion", "Sin descripción")).strip(),
                }
                for c in data
                if str(c.get("codigo", "")).strip()
            ]
    except Exception:
        pass
    return list(CPC_BASE_EJEMPLO)


def guardar_catalogo_cpc(registros: list[dict]) -> None:
    if CPC_STORE.exists():
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        (CPC_HIST / f"catalogo_cpc_{ts}.json").write_text(
            CPC_STORE.read_text(encoding="utf-8"), encoding="utf-8"
        )
    limpios = [
        {
            "codigo": str(r.get("codigo", "")).strip(),
            "descripcion": str(r.get("descripcion", "Sin descripción")).strip(),
        }
        for r in registros
        if str(r.get("codigo", "")).strip()
    ]
    CPC_STORE.write_text(json.dumps(limpios, ensure_ascii=False, indent=2), encoding="utf-8")


def cargar_modelos_meta() -> dict:
    if not MODELOS_META_STORE.exists():
        return {}
    try:
        data = json.loads(MODELOS_META_STORE.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return {}
        # Migración limpia si existía estructura plana anterior
        migrado = {}
        for k, v in data.items():
            if k in TIPOS_CONTRATACION and isinstance(v, dict):
                migrado[k] = v
            elif k in TIPOS_MODELO_DOCUMENTO and isinstance(v, dict):
                for t in TIPOS_CONTRATACION:
                    migrado.setdefault(t, {})[k] = v
        if migrado:
            return migrado
        return data
    except Exception:
        return {}


def guardar_modelos_meta(meta: dict) -> None:
    MODELOS_META_STORE.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def obtener_modelo_guardado(modelos_meta: dict, tipo_contratacion: str, tipo_documento: str) -> dict:
    por_tipo = modelos_meta.get(tipo_contratacion, {})
    if isinstance(por_tipo, dict) and tipo_documento in por_tipo:
        return por_tipo[tipo_documento]
    return {}


def extraer_texto_archivo(uploaded_file) -> str:
    if uploaded_file is None:
        return ""
    nombre = uploaded_file.name.lower()
    raw = bytes(uploaded_file.getbuffer())

    if nombre.endswith((".txt", ".md", ".csv", ".json")):
        for enc in ("utf-8-sig", "utf-8", "latin-1", "cp1252"):
            try:
                return raw.decode(enc)
            except UnicodeDecodeError:
                continue
        return raw.decode("utf-8", errors="ignore")

    if nombre.endswith(".xlsx"):
        try:
            import openpyxl  # type: ignore

            wb = openpyxl.load_workbook(io.BytesIO(raw), data_only=True, read_only=True)
            lineas = []
            for ws in wb.worksheets:
                lineas.append(f"[Hoja: {ws.title}]")
                for row in ws.iter_rows(values_only=True):
                    vals = [str(c).strip() for c in row if c is not None and str(c).strip()]
                    if vals:
                        lineas.append(" | ".join(vals))
            wb.close()
            return "\n".join(lineas)
        except Exception as e:
            return f"[No se pudo leer XLSX automáticamente: {e}]"

    if nombre.endswith(".docx"):
        try:
            import docx  # type: ignore

            doc = docx.Document(io.BytesIO(raw))
            partes = [p.text for p in doc.paragraphs if p.text.strip()]
            for t in doc.tables:
                for row in t.rows:
                    partes.append(" | ".join(c.text.strip() for c in row.cells))
            return "\n".join(partes)
        except Exception as e:
            return f"[No se pudo leer DOCX automáticamente: {e}]"

    if nombre.endswith(".pdf"):
        try:
            from pypdf import PdfReader  # type: ignore

            reader = PdfReader(io.BytesIO(raw))
            return "\n".join((page.extract_text() or "") for page in reader.pages)
        except Exception as e:
            return f"[No se pudo leer PDF automáticamente: {e}]"

    return ""


def mapear_tipo_documento_a_modelo(sel_doc: str, tipo_compra: str) -> str:
    low = sel_doc.lower()
    if "necesidad" in low:
        return "Informe de necesidad"
    if "tdr" in low or "especificaciones" in low or "pliegos" in low:
        return "Términos de referencia / Especificaciones técnicas"
    if "cate" in low or "catálogo electrónico" in low or "catalogo electronico" in low:
        return "Certificación de verificación de CATE"
    if "orden de compra" in low and "correspondencia" in low:
        return "Proyecto de Orden de compra correspondencia (Excel)"
    if "estudio de mercado" in low or "proformas" in low:
        return "Estudio de mercado"
    if "pap" in low:
        return "Solicitud de certificación PAP"
    if "presupuestaria" in low or "presupuesto" in low:
        return "Solicitud de certificación presupuestaria"
    if "designación" in low or "designacion" in low or "administrador" in low:
        return "Designación de administrador de Orden de Compra y/o Contrato"
    if "entrega de expediente" in low:
        return "Entrega de expediente de contratación"
    if "orden de compra" in low or "contrato" in low:
        return "Orden de Compra y/o Contrato"
    if tipo_compra == "Consultoría":
        return "Términos de referencia / Especificaciones técnicas"
    return "Informe de necesidad"


def extraer_fundamento_normativo_relevante(tipo_modelo: str, max_lineas: int = 12) -> str:
    palabras_clave = {
        "Informe de necesidad": ("necesidad", "art. 17", "planificación", "planificacion", "rglosncp"),
        "Términos de referencia / Especificaciones técnicas": ("especificaciones", "términos de referencia", "terminos de referencia", "vigencia tecnológica", "mejor valor"),
        "Certificación de verificación de CATE": ("catálogo", "catalogo", "cate", "soce"),
        "Proyecto de Orden de compra correspondencia (Excel)": ("orden de compra", "catálogo", "plazo", "entrega"),
        "Estudio de mercado": ("estudio de mercado", "proforma", "presupuesto referencial", "ínfima", "infima"),
        "Solicitud de certificación PAP": ("pap", "plan anual", "planificación", "planificacion"),
        "Solicitud de certificación presupuestaria": ("presupuest", "plurianual", "certificación", "coa", "finanzas"),
        "Orden de Compra y/o Contrato": ("contrato", "orden de compra", "cláusula", "clausula", "garantía"),
        "Designación de administrador de Orden de Compra y/o Contrato": ("administrador", "designación", "designacion", "responsabilidad"),
        "Entrega de expediente de contratación": ("expediente", "archivo", "custodia", "contraloría", "contraloria"),
    }.get(tipo_modelo, ("losncp", "rglosncp"))

    hallazgos: list[str] = []
    for p in sorted(NORMATIVA_VIGENTE.glob("*")):
        if p.name == ".gitkeep":
            continue

        class FakeUpload:
            def __init__(self, path: Path):
                self.name = path.name
                self._raw = path.read_bytes()

            def getbuffer(self):
                return self._raw

        txt = extraer_texto_archivo(FakeUpload(p))
        for ln in txt.splitlines():
            limpia = ln.strip()
            if len(limpia) < 25:
                continue
            low = limpia.lower()
            if any(k in low for k in palabras_clave):
                hallazgos.append(f"[{p.name}] {limpia[:240]}")
                if len(hallazgos) >= max_lineas:
                    break
        if len(hallazgos) >= max_lineas:
            break

    if not hallazgos:
        activas = [p.name for p in sorted(NORMATIVA_VIGENTE.glob("*")) if p.name != ".gitkeep"]
        if activas:
            return "Normativa cargada de referencia: " + ", ".join(activas[:6])
        return "Sin normativa cargada en el Repositorio Legal Vigente."
    return "\n".join(hallazgos)


def listar_proyectos() -> list[str]:
    archivos = sorted(PROYECTOS_DIR.glob("*.json"))
    return [p.stem for p in archivos]


def guardar_proyecto_actual(nombre_proyecto: str) -> tuple[bool, str]:
    limpio = re.sub(r"[^A-Za-z0-9 _-]+", "", (nombre_proyecto or "").strip()).strip()
    if not limpio:
        return False, "Ingresa un nombre válido para el proyecto."
    slug = re.sub(r"\s+", "_", limpio)[:60]
    estado_cp = {
        str(k): _sanear_para_json(v)
        for k, v in st.session_state.items()
        if str(k).startswith("cp_")
    }
    payload = {
        "nombre_proyecto": limpio,
        "actualizado_en": datetime.now().isoformat(timespec="seconds"),
        "estado_cp": estado_cp,
    }
    (PROYECTOS_DIR / f"{slug}.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    st.session_state["cp_proyecto_actual"] = limpio
    return True, f"Proyecto '{limpio}' guardado."


def cargar_proyecto(nombre_stem: str) -> tuple[bool, str]:
    ruta = PROYECTOS_DIR / f"{nombre_stem}.json"
    if not ruta.exists():
        return False, "No se encontró el proyecto seleccionado."
    payload = json.loads(ruta.read_text(encoding="utf-8"))
    estado_cp = payload.get("estado_cp", {})
    if isinstance(estado_cp, dict):
        for k, v in estado_cp.items():
            if str(k).startswith("cp_"):
                st.session_state[k] = v
    st.session_state["cp_proyecto_actual"] = payload.get("nombre_proyecto", nombre_stem)
    return True, f"Proyecto '{st.session_state['cp_proyecto_actual']}' cargado."


def crear_nuevo_proyecto(nombre_proyecto: str) -> tuple[bool, str]:
    limpio = re.sub(r"[^A-Za-z0-9 _-]+", "", (nombre_proyecto or "").strip()).strip()
    if not limpio:
        return False, "Escribe un nombre para el nuevo proyecto."
    entidad_actual = st.session_state.get("cp_entidad", "")
    ambito_actual = st.session_state.get("cp_ambito", "Planta Central")
    modelos_por_tipo_actual = st.session_state.get("cp_modelos_por_tipo", {})

    for k in list(st.session_state.keys()):
        if str(k).startswith("cp_") and k not in ("cp_vista", "cp_cpc_last_error"):
            del st.session_state[k]

    st.session_state["cp_proyecto_actual"] = limpio
    st.session_state["cp_entidad"] = entidad_actual
    st.session_state["cp_ambito"] = ambito_actual
    st.session_state["cp_tipo_compra"] = "Bien"
    st.session_state["cp_tipo_recursos"] = "Solo recursos presentes"
    st.session_state["cp_docs_generados"] = {}
    st.session_state["cp_docs_por_tipo"] = {t: {} for t in TIPOS_CONTRATACION}
    st.session_state["cp_modelos_por_tipo"] = modelos_por_tipo_actual
    st.session_state["cp_cpc_seleccion"] = []
    st.session_state["cp_cpc_cantidades"] = {}
    st.session_state["cp_cpc_precios"] = {}
    st.session_state["cp_cpc_items"] = []
    st.session_state["cp_presupuesto_referencial"] = 0.0
    st.session_state["cp_origen_presupuesto"] = "Pendiente de Estudio de Mercado / Simulación"
    guardar_proyecto_actual(limpio)
    return True, f"Nuevo proyecto '{limpio}' creado (conservando modelos por tipo de contratación)."


def generar_excel_orden_compra_correspondencia(
    entidad: str,
    objeto: str,
    tipo_recursos: str,
    items_cpc: list[dict],
    monto_ref: float,
) -> tuple[bytes, str]:
    filas = [
        ["ENTIDAD CONTRATANTE", entidad or "Por definir"],
        ["OBJETO", objeto or "Por definir"],
        ["RÉGIMEN DE RECURSOS", tipo_recursos],
        ["FECHA", datetime.now().strftime("%Y-%m-%d")],
        [],
        ["CODIGO_CPC", "DESCRIPCION_CPC", "CANTIDAD", "ESTIMACION_PREVIA_USD", "SUBTOTAL_PREVIO_USD"],
    ]
    if items_cpc:
        for x in items_cpc:
            filas.append(
                [
                    x.get("codigo", ""),
                    x.get("descripcion", ""),
                    x.get("cantidad", 0),
                    x.get("precio_unitario", 0),
                    x.get("subtotal", 0),
                ]
            )
    else:
        filas.append(["", "Sin CPC seleccionados", 0, 0, 0])
    filas.append([])
    filas.append(["PRESUPUESTO_REFERENCIAL_USD", round(float(monto_ref or 0.0), 2)])

    try:
        import openpyxl  # type: ignore

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Orden_Compra_Corr"
        for fila in filas:
            ws.append(fila)
        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    except Exception:
        out = io.StringIO()
        writer = csv.writer(out)
        for fila in filas:
            writer.writerow(fila)
        return out.getvalue().encode("utf-8-sig"), "text/csv"


def parsear_cpc_desde_archivo(uploaded_file) -> list[dict]:
    """Carga código CPC y descripción respetando comillas y texto íntegro del archivo."""
    nombre = uploaded_file.name.lower()
    raw = bytes(uploaded_file.getbuffer())
    encontrados: list[dict] = []

    if nombre.endswith(".xlsx"):
        try:
            import openpyxl  # type: ignore
        except Exception as e:
            st.session_state["cp_cpc_last_error"] = f"Falta openpyxl en requirements.txt: {e}"
            return []

        try:
            wb = openpyxl.load_workbook(io.BytesIO(raw), data_only=True, read_only=True)
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True):
                    vals = [str(c) if c is not None else "" for c in row]
                    if not any(v.strip() for v in vals):
                        continue
                    cod_idx = None
                    codigo = ""
                    for idx, val in enumerate(vals):
                        compacto = re.sub(r"[.\s-]", "", val.strip())
                        if re.fullmatch(r"\d{5,12}", compacto):
                            cod_idx = idx
                            codigo = compacto
                            break
                    if cod_idx is None:
                        continue
                    desc = ""
                    for idx, val in enumerate(vals):
                        v_strip = val.strip()
                        if idx != cod_idx and len(v_strip) >= 2 and not re.fullmatch(r"[\d.,\s-]+", v_strip):
                            desc = v_strip
                            break
                    encontrados.append({"codigo": codigo, "descripcion": desc or "Sin descripción"})
            wb.close()
            st.session_state["cp_cpc_last_error"] = ""
        except Exception as e:
            st.session_state["cp_cpc_last_error"] = f"Error leyendo XLSX: {e}"
            return []

    elif nombre.endswith(".xls"):
        st.session_state["cp_cpc_last_error"] = (
            "El formato .xls antiguo no es compatible con openpyxl; guárdalo como .xlsx o .csv."
        )
        return []

    else:
        texto = extraer_texto_archivo(uploaded_file)
        muestra = "\n".join(texto.splitlines()[:25])
        delim = (
            ";"
            if muestra.count(";") > muestra.count(",")
            else ("\t" if muestra.count("\t") > muestra.count(",") else ",")
        )
        reader = csv.reader(io.StringIO(texto), delimiter=delim)
        for fila in reader:
            if not fila or not any(c.strip() for c in fila):
                continue
            primera = fila[0].strip()
            if primera.lower() in ("cpc n9", "codigo", "código", "cpc", "indicaciones") or primera.startswith(
                ("1. ", "2. ")
            ):
                continue
            compacto = re.sub(r"[.\s-]", "", primera)
            if not re.fullmatch(r"\d{5,12}", compacto):
                continue
            desc = fila[1].strip() if len(fila) > 1 and fila[1].strip() else "Sin descripción"
            encontrados.append({"codigo": compacto, "descripcion": desc})
        st.session_state["cp_cpc_last_error"] = ""

    dedup: dict[str, dict] = {}
    for item in encontrados:
        dedup[item["codigo"]] = item
    return list(dedup.values())


def extraer_fechas_y_cantidades(texto: str) -> dict:
    fechas = re.findall(r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})\b", texto)
    cantidades = re.findall(
        r"\b(\d+(?:[.,]\d+)?)\s*(?:unidades?|unid\.?|u\.?|items?|equipos?|servicios?|meses?|días?|litros?|galones?|resmas?|cajas?)\b",
        texto,
        flags=re.IGNORECASE,
    )
    nums = []
    for c in cantidades:
        try:
            nums.append(float(c.replace(",", ".")))
        except ValueError:
            pass
    return {
        "fechas": fechas[:8],
        "cantidades": nums,
        "total_detectado": sum(nums) if nums else None,
    }


def construir_justificacion_comparativa(
    objeto: str,
    antecedente_corto: str,
    texto_anterior: str,
    items_cpc: list[dict],
    fecha_venc_prev: str,
) -> str:
    total_actual = sum(float(x.get("cantidad", 0) or 0) for x in items_cpc)
    meta_prev = extraer_fechas_y_cantidades(texto_anterior)
    prev_total = meta_prev["total_detectado"]
    fechas_txt = ", ".join(meta_prev["fechas"]) if meta_prev["fechas"] else "no identificadas en el documento"
    venc_txt = fecha_venc_prev.strip() if fecha_venc_prev.strip() else fechas_txt

    if prev_total is not None and total_actual > 0:
        diff = total_actual - prev_total
        if abs(diff) < 1e-9:
            comparativa = (
                f"La cantidad proyectada actual ({total_actual:g}) es equivalente a la registrada en la contratación anterior ({prev_total:g})."
            )
        elif diff > 0:
            pct = (diff / prev_total) * 100 if prev_total else 0
            comparativa = (
                f"La cantidad proyectada actual ({total_actual:g}) es MAYOR en {diff:g} unidades/ítems (+{pct:.1f}%) respecto a la contratación anterior ({prev_total:g}), "
                "sustentada en el crecimiento operativo, cobertura institucional o reposición de stock."
            )
        else:
            pct = (abs(diff) / prev_total) * 100 if prev_total else 0
            comparativa = (
                f"La cantidad proyectada actual ({total_actual:g}) es MENOR en {abs(diff):g} unidades/ítems (-{pct:.1f}%) respecto a la contratación anterior ({prev_total:g}), "
                "respondiendo a optimización del gasto, saldos disponibles o ajuste de demanda."
            )
    else:
        comparativa = (
            f"Cantidad total proyectada en el presente requerimiento: {total_actual:g}. "
            "No se extrajo un total numérico unívoco de la contratación anterior; contrastar con el cuadro de entregas del expediente previo."
        )

    antecedente_txt = antecedente_corto.strip() or "Requerimiento institucional de continuidad operativa."
    return (
        f"Antecedente: {antecedente_txt} "
        f"Referencia de vigencia/vencimiento anterior: {venc_txt}. "
        f"{comparativa} "
        f"Objeto de contratación: {objeto or '[Por definir]'}."
    )


def generar_docx_bytes(
    titulo: str,
    entidad: str,
    texto_documento: str,
    img_inst_path: Path | None,
    logo_epro_path: Path | None,
) -> bytes | None:
    try:
        from docx import Document  # type: ignore
        from docx.shared import Inches, Pt, RGBColor  # type: ignore
    except Exception:
        return None

    doc = Document()
    section = doc.sections[0]
    header = section.header
    hp = header.paragraphs[0]
    run_h = hp.add_run(f"{entidad or 'ENTIDAD CONTRATANTE'}  |  {titulo}")
    run_h.font.size = Pt(9)
    run_h.font.color.rgb = RGBColor(0x5C, 0x62, 0x6E)

    if img_inst_path and img_inst_path.exists():
        p_img = doc.add_paragraph()
        p_img.add_run().add_picture(str(img_inst_path), width=Inches(2.4))
    elif logo_epro_path and logo_epro_path.exists():
        p_img = doc.add_paragraph()
        p_img.add_run().add_picture(str(logo_epro_path), width=Inches(1.6))

    p_title = doc.add_heading(titulo, level=1)
    for run in p_title.runs:
        run.font.color.rgb = RGBColor(0xC8, 0x53, 0x0A)

    for linea in texto_documento.splitlines():
        p = doc.add_paragraph(linea)
        p.paragraph_format.space_after = Pt(3)
        for r in p.runs:
            r.font.size = Pt(10)

    footer = section.footer
    fp = footer.paragraphs[0]
    run_f = fp.add_run("Generado con Sistema de Contratación Pública — E-PRO (eproec2023@gmail.com)")
    run_f.font.size = Pt(8)
    run_f.font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def construir_respaldo_zip() -> bytes:
    """Empaqueta estado del proyecto, catálogo CPC, modelos por tipo, proyectos, borradores y branding en un ZIP."""
    buf = io.BytesIO()
    estado_cp = {
        str(k): _sanear_para_json(v)
        for k, v in st.session_state.items()
        if str(k).startswith("cp_")
    }
    manifesto = {
        "exportado_en": datetime.now().isoformat(timespec="seconds"),
        "proyecto": st.session_state.get("cp_proyecto_actual", ""),
        "entidad": st.session_state.get("cp_entidad", ""),
        "estado_cp": estado_cp,
        "normativa_activa": [
            p.name for p in sorted(NORMATIVA_VIGENTE.glob("*")) if p.name != ".gitkeep"
        ],
    }

    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "backup_manifest.json",
            json.dumps(manifesto, ensure_ascii=False, indent=2, default=str),
        )

        if CPC_STORE.exists():
            zf.write(CPC_STORE, arcname="data/cpc/catalogo_cpc.json")

        for carpeta in (
            CPC_HIST,
            PLANTILLAS_DIR,
            MODELOS_DOC_DIR,
            PROYECTOS_DIR,
            EXPEDIENTES_DIR,
            BRANDING_DIR,
        ):
            for archivo in sorted(carpeta.rglob("*")):
                if archivo.is_file() and archivo.name != ".gitkeep":
                    rel = archivo.relative_to(BASE_DIR).as_posix()
                    zf.write(archivo, arcname=rel)

        docs_por_tipo = st.session_state.get("cp_docs_por_tipo", {})
        if isinstance(docs_por_tipo, dict):
            for tipo_c, docs in docs_por_tipo.items():
                if isinstance(docs, dict):
                    for idx, (clave, contenido) in enumerate(docs.items(), start=1):
                        nombre_seguro = re.sub(r"[^A-Za-z0-9_-]+", "_", str(clave))[:60]
                        zf.writestr(
                            f"borradores/{_slug_tipo(tipo_c)}/{idx:02d}_{nombre_seguro}.txt",
                            str(contenido),
                        )

    return buf.getvalue()


def restaurar_respaldo_zip(uploaded_zip) -> tuple[bool, str]:
    """Restaura estado cp_*, catálogo CPC y archivos de respaldo desde un ZIP."""
    try:
        raw = bytes(uploaded_zip.getbuffer())
        with zipfile.ZipFile(io.BytesIO(raw), "r") as zf:
            nombres = set(zf.namelist())
            if "backup_manifest.json" not in nombres:
                return False, "El archivo ZIP no contiene backup_manifest.json."

            manifesto = json.loads(zf.read("backup_manifest.json").decode("utf-8"))
            estado_cp = manifesto.get("estado_cp", {})
            if isinstance(estado_cp, dict):
                for k, v in estado_cp.items():
                    if str(k).startswith("cp_"):
                        st.session_state[k] = v

            base_resolved = BASE_DIR.resolve()
            for miembro in zf.namelist():
                if miembro.endswith("/") or miembro == "backup_manifest.json" or miembro.startswith("borradores/"):
                    continue
                destino = (BASE_DIR / miembro).resolve()
                if base_resolved not in destino.parents and destino != base_resolved:
                    continue
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_bytes(zf.read(miembro))

        return True, "Respaldo restaurado correctamente."
    except Exception as e:
        return False, f"Error al restaurar el respaldo: {e}"


def render_selector_cpc_y_cantidades(tipo_compra: str, prefijo_key: str) -> tuple[list[dict], float]:
    catalogo = cargar_catalogo_cpc()
    etiquetas = {f"{c['codigo']} — {c['descripcion']}": c for c in catalogo}
    seleccion_key = f"{prefijo_key}_{_slug_tipo(tipo_compra)}_cpc_sel"
    prev_sel = st.session_state.get("cp_cpc_seleccion_por_tipo", {}).get(tipo_compra, [])
    valid_defaults = [k for k in prev_sel if k in etiquetas]

    seleccion = st.multiselect(
        f"Códigos CPC SERCOP (búsqueda por código o descripción · Tipo elegido: {tipo_compra})",
        options=list(etiquetas.keys()),
        default=valid_defaults,
        key=seleccion_key,
        placeholder="Escribe un código CPC o palabra clave...",
    )
    st.session_state.setdefault("cp_cpc_seleccion_por_tipo", {})[tipo_compra] = seleccion
    st.session_state["cp_cpc_seleccion"] = seleccion

    if seleccion:
        with st.expander("Ver descripción íntegra del CPC seleccionado (sin recorte visual)", expanded=True):
            for etiqueta in seleccion:
                info = etiquetas[etiqueta]
                st.markdown(f"- **`{info['codigo']}`:** {info['descripcion']}")

    cantidades_prev = st.session_state.get("cp_cpc_cantidades_por_tipo", {}).get(tipo_compra, {})
    precios_prev = st.session_state.get("cp_cpc_precios_por_tipo", {}).get(tipo_compra, {})
    items_resultado: list[dict] = []
    subtotal_total = 0.0

    if seleccion:
        st.markdown(
            "**Cantidades y estimación previa por código CPC seleccionado** "
            "*(el presupuesto referencial definitivo se fija en Estudio de Mercado o Simulación de Catálogo)*"
        )
        for idx, etiqueta in enumerate(seleccion):
            info = etiquetas[etiqueta]
            cod = info["codigo"]
            col_a, col_b, col_c, col_d = st.columns([3, 1.2, 1.2, 1.2])
            with col_a:
                st.markdown(f"`{cod}` — {info['descripcion']}")
            with col_b:
                cant = st.number_input(
                    "Cantidad",
                    min_value=0.0,
                    value=float(cantidades_prev.get(cod, 1.0)),
                    step=1.0,
                    key=f"{prefijo_key}_{_slug_tipo(tipo_compra)}_cant_{cod}_{idx}",
                )
            with col_c:
                p_unit = st.number_input(
                    "Estimación previa ($)",
                    min_value=0.0,
                    value=float(precios_prev.get(cod, 0.0)),
                    step=0.01,
                    key=f"{prefijo_key}_{_slug_tipo(tipo_compra)}_punit_{cod}_{idx}",
                )
            with col_d:
                sub = cant * p_unit
                subtotal_total += sub
                st.metric("Subtotal previo", f"${sub:,.2f}")

            cantidades_prev[cod] = cant
            precios_prev[cod] = p_unit
            items_resultado.append(
                {
                    "codigo": cod,
                    "descripcion": info["descripcion"],
                    "tipo": tipo_compra,
                    "cantidad": cant,
                    "precio_unitario": p_unit,
                    "subtotal": sub,
                }
            )

        st.session_state.setdefault("cp_cpc_cantidades_por_tipo", {})[tipo_compra] = cantidades_prev
        st.session_state.setdefault("cp_cpc_precios_por_tipo", {})[tipo_compra] = precios_prev
        st.session_state["cp_cpc_cantidades"] = cantidades_prev
        st.session_state["cp_cpc_precios"] = precios_prev
        st.session_state["cp_cpc_items"] = items_resultado
    else:
        st.session_state["cp_cpc_items"] = []

    return items_resultado, subtotal_total


def render_presupuesto_por_etapa(proceso: str, slug: str, subtotal_previo_cpc: float) -> tuple[float, str, str]:
    """Calcula el presupuesto referencial según el proceso: Simulación en Catálogo Electrónico o Estudio de Mercado en los demás."""
    es_catalogo = "Catálogo Electrónico" in proceso
    st.divider()

    if es_catalogo:
        st.subheader("Simulación de Compra en Catálogo Electrónico (3.5-DA-P02)")
        st.caption(
            "En Catálogo Electrónico no se realiza estudio de mercado; el presupuesto referencial / monto de orden de compra se determina con la simulación SOCE."
        )
        s1, s2, s3 = st.columns(3)
        with s1:
            monto_sim = st.number_input(
                "Monto simulado en Catálogo Electrónico ($)",
                min_value=0.0,
                value=float(st.session_state.get("cp_sim_catalogo_monto", subtotal_previo_cpc)),
                step=1.0,
                key=f"cp_sim_cat_{slug}",
            )
        with s2:
            flete_sim = st.number_input(
                "Flete / envío / recargo adicional ($)",
                min_value=0.0,
                value=float(st.session_state.get("cp_sim_catalogo_flete", 0.0)),
                step=1.0,
                key=f"cp_flete_cat_{slug}",
            )
        with s3:
            ref_sim_codigo = st.text_input(
                "Código / referencia simulación SOCE",
                value=st.session_state.get("cp_sim_soce_ref", ""),
                placeholder="Ej. SIM-SOCE-2026-001",
                key=f"cp_soce_ref_{slug}",
            )
        total_ref = monto_sim + flete_sim
        origen = f"Simulación de Compra en Catálogo Electrónico ({ref_sim_codigo or 'sin código SOCE'})"
        st.session_state["cp_sim_catalogo_monto"] = monto_sim
        st.session_state["cp_sim_catalogo_flete"] = flete_sim
        st.session_state["cp_sim_soce_ref"] = ref_sim_codigo
    else:
        st.subheader("Estudio de Mercado — Determinación del Presupuesto Referencial")
        st.caption(
            "Ingresa las proformas o cotizaciones recabadas en el estudio de mercado para calcular el presupuesto referencial."
        )
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            prof_1 = st.number_input(
                "Proforma / Cotización 1 ($)",
                min_value=0.0,
                value=float(st.session_state.get("cp_prof_1", subtotal_previo_cpc)),
                step=1.0,
                key=f"cp_prof1_{slug}",
            )
        with m2:
            prof_2 = st.number_input(
                "Proforma / Cotización 2 ($)",
                min_value=0.0,
                value=float(st.session_state.get("cp_prof_2", 0.0)),
                step=1.0,
                key=f"cp_prof2_{slug}",
            )
        with m3:
            prof_3 = st.number_input(
                "Proforma / Cotización 3 ($)",
                min_value=0.0,
                value=float(st.session_state.get("cp_prof_3", 0.0)),
                step=1.0,
                key=f"cp_prof3_{slug}",
            )
        with m4:
            criterio_em = st.selectbox(
                "Criterio de cálculo",
                ["Promedio válidas", "Menor valor válida", "Mediana válidas"],
                key=f"cp_criterio_em_{slug}",
            )

        validas = [v for v in (prof_1, prof_2, prof_3) if v > 0]
        if not validas:
            total_ref = 0.0
        elif criterio_em == "Menor valor válida":
            total_ref = min(validas)
        elif criterio_em == "Mediana válidas":
            orden = sorted(validas)
            mid = len(orden) // 2
            total_ref = orden[mid] if len(orden) % 2 else (orden[mid - 1] + orden[mid]) / 2
        else:
            total_ref = sum(validas) / len(validas)

        origen = f"Estudio de Mercado ({criterio_em}, {len(validas)} proforma(s) válida(s))"
        st.session_state["cp_prof_1"] = prof_1
        st.session_state["cp_prof_2"] = prof_2
        st.session_state["cp_prof_3"] = prof_3

    col_r1, col_r2 = st.columns([2, 1])
    with col_r1:
        st.metric("Presupuesto Referencial calculado", f"${total_ref:,.2f}")
    with col_r2:
        if st.button("Fijar presupuesto referencial", key=f"cp_fijar_ref_{slug}"):
            st.session_state["cp_presupuesto_referencial"] = total_ref
            st.session_state["cp_origen_presupuesto"] = origen
            st.success(f"Presupuesto referencial fijado: ${total_ref:,.2f}")

    st.session_state.setdefault("cp_presupuesto_referencial", 0.0)
    st.session_state.setdefault("cp_origen_presupuesto", "Pendiente de Estudio de Mercado / Simulación")
    return total_ref, origen, ("Simulación Catálogo Electrónico" if es_catalogo else "Estudio de Mercado")


st.markdown(ESTILOS_EPRO, unsafe_allow_html=True)

st.session_state.setdefault("cp_proyecto_actual", "Proyecto Principal")
st.session_state.setdefault("cp_entidad", "")
st.session_state.setdefault("cp_docs_generados", {})
st.session_state.setdefault("cp_docs_por_tipo", {t: {} for t in TIPOS_CONTRATACION})
st.session_state.setdefault("cp_modelos_por_tipo", {t: {} for t in TIPOS_CONTRATACION})
st.session_state.setdefault("cp_tipo_compra", "Bien")
st.session_state.setdefault("cp_ambito", "Planta Central")
st.session_state.setdefault("cp_tipo_recursos", "Solo recursos presentes")
st.session_state.setdefault("cp_detalle_plurianual", "")
st.session_state.setdefault("cp_cpc_seleccion", [])
st.session_state.setdefault("cp_cpc_seleccion_por_tipo", {t: [] for t in TIPOS_CONTRATACION})
st.session_state.setdefault("cp_cpc_cantidades", {})
st.session_state.setdefault("cp_cpc_cantidades_por_tipo", {t: {} for t in TIPOS_CONTRATACION})
st.session_state.setdefault("cp_cpc_precios", {})
st.session_state.setdefault("cp_cpc_precios_por_tipo", {t: {} for t in TIPOS_CONTRATACION})
st.session_state.setdefault("cp_cpc_items", [])
st.session_state.setdefault("cp_texto_doc_anterior", "")
st.session_state.setdefault("cp_nombre_doc_anterior", "")
st.session_state.setdefault("cp_cpc_last_error", "")
st.session_state.setdefault("cp_presupuesto_referencial", 0.0)
st.session_state.setdefault("cp_origen_presupuesto", "Pendiente de Estudio de Mercado / Simulación")

logo_epro = encontrar_logo_epro()
img_inst_activa = IMG_INSTITUCIONAL_PATH if IMG_INSTITUCIONAL_PATH.exists() else None

with st.sidebar:
    if logo_epro:
        st.image(str(logo_epro), use_container_width=True)
    else:
        st.markdown(
            """
            <div style="background:#14161B;border:1px solid #E86A17;border-radius:10px;padding:12px;text-align:center;margin-bottom:10px;">
                <span style="font-size:1.5rem;font-weight:900;letter-spacing:2px;color:#FFFFFF;">E-PRO</span>
                <span style="font-size:1.3rem;font-weight:800;color:#E86A17;"> ||</span>
                <div style="font-size:0.72rem;color:#C4C9D4;">Contratación Pública · Ecuador</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.session_state["cp_entidad"] = st.text_input(
        "Entidad contratante",
        value=st.session_state["cp_entidad"],
        placeholder="Nombre del cliente / entidad",
        key="cp_entidad_input",
    )

    with st.expander("Branding e Imagen Institucional (opcional)"):
        up_logo = st.file_uploader("Logo E-PRO (PNG/JPG)", type=["png", "jpg", "jpeg"], key="cp_up_logo_epro")
        if up_logo:
            LOGO_EPRO_PATH.write_bytes(bytes(up_logo.getbuffer()))
            st.success("Logo E-PRO guardado.")
            st.rerun()

        up_img_inst = st.file_uploader(
            "Imagen institucional / membrete para documentos",
            type=["png", "jpg", "jpeg"],
            key="cp_up_img_inst",
        )
        if up_img_inst:
            IMG_INSTITUCIONAL_PATH.write_bytes(bytes(up_img_inst.getbuffer()))
            st.success("Imagen institucional acoplada.")
            st.rerun()

        if img_inst_activa:
            st.image(str(img_inst_activa), caption="Membrete activo", use_container_width=True)
            if st.button("Quitar imagen institucional", key="cp_rm_img_inst"):
                img_inst_activa.unlink(missing_ok=True)
                st.rerun()

    vista = st.radio(
        "Flujo",
        [
            "0. Repositorio Legal Vigente",
            "0.5 Catálogo CPC SERCOP",
            "1. Proyecto y Actores",
            "1.5 Modelos de Documentos",
            "2. Módulos Art. 17 RGLOSNCP",
            "3. Respaldo y Restauración",
        ],
        key="cp_vista",
    )

logo_uri = imagen_a_data_uri(logo_epro)
img_inst_uri = imagen_a_data_uri(img_inst_activa)

st.markdown(
    f"""
    <div class="epro-hero">
        <div>
            <span class="epro-badge">Art. 17 RGLOSNCP · Marca Blanca</span>
            <h1 class="epro-hero-title">Sistema de Contratación Pública</h1>
            <p class="epro-hero-sub">Proyecto: <strong>{st.session_state.get("cp_proyecto_actual") or "Sin nombre"}</strong> · Entidad: <strong>{st.session_state.get("cp_entidad") or "Por definir"}</strong></p>
        </div>
        {f'<img src="{logo_uri}" style="max-height:58px;border-radius:8px;background:#FFFFFF;padding:4px 8px;" />' if logo_uri else '<div style="font-weight:800;font-size:1.2rem;color:#FFA25C;">E-PRO</div>'}
    </div>
    """,
    unsafe_allow_html=True,
)

# Barra de gestión multi-proyecto (Nuevo Proyecto / Guardar / Cargar)
with st.container():
    pb1, pb2, pb3, pb4 = st.columns([2.2, 1.8, 1.0, 1.0])
    with pb1:
        nombre_proy_input = st.text_input(
            "Nombre del proyecto activo",
            value=st.session_state.get("cp_proyecto_actual", "Proyecto Principal"),
            key="cp_nombre_proy_input",
        )
    with pb2:
        guardados = listar_proyectos()
        sel_proy = st.selectbox(
            "Proyectos guardados",
            options=[""] + guardados,
            key="cp_sel_proy_guardado",
            format_func=lambda x: "Seleccionar para abrir..." if x == "" else x,
        )
    with pb3:
        st.write("")
        if st.button("Nuevo proyecto", use_container_width=True, key="cp_btn_nuevo_proy"):
            ok, msg = crear_nuevo_proyecto(nombre_proy_input)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.warning(msg)
    with pb4:
        st.write("")
        if st.button("Guardar proyecto", type="primary", use_container_width=True, key="cp_btn_guardar_proy"):
            ok, msg = guardar_proyecto_actual(nombre_proy_input)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.warning(msg)
    if sel_proy and st.button(f"Abrir proyecto '{sel_proy}'", key="cp_btn_abrir_proy"):
        ok, msg = cargar_proyecto(sel_proy)
        if ok:
            st.success(msg)
            st.rerun()
        else:
            st.error(msg)

normas_activas = [p for p in sorted(NORMATIVA_VIGENTE.glob("*")) if p.name != ".gitkeep"]
modelos_meta = cargar_modelos_meta()

if vista == "0. Repositorio Legal Vigente":
    st.markdown('<div class="epro-card">', unsafe_allow_html=True)
    st.subheader("Repositorio Legal Vigente (Previo obligatorio)")
    st.caption(
        "Carga o reemplaza normativa vigente; al subir un archivo con el mismo nombre, la versión anterior se archiva en histórico."
    )
    cargados = st.file_uploader(
        "Subir o reemplazar normativa (PDF, DOCX, TXT, MD)",
        type=["pdf", "docx", "txt", "md"],
        accept_multiple_files=True,
        key="cp_norma_uploader",
    )
    if cargados:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        for f in cargados:
            raw = bytes(f.getbuffer())
            h = hashlib.sha256(raw).hexdigest()[:10]
            dest = NORMATIVA_VIGENTE / f.name
            if dest.exists():
                (NORMATIVA_HIST / f"{dest.stem}_{ts}_{h}{dest.suffix}").write_bytes(dest.read_bytes())
            dest.write_bytes(raw)
        st.success("Normativa actualizada y respaldo histórico guardado.")
        st.rerun()

    if normas_activas:
        st.markdown("**Normativa activa**")
        for p in normas_activas:
            st.write(f"- `{p.name}`")
    else:
        st.warning("Aún no hay normativa cargada. Súbela aquí antes de generar documentos oficiales.")
    st.markdown("</div>", unsafe_allow_html=True)

elif vista == "0.5 Catálogo CPC SERCOP":
    st.markdown('<div class="epro-card">', unsafe_allow_html=True)
    st.subheader("Catálogo CPC SERCOP")
    st.caption(
        "Carga o reemplaza el listado oficial de códigos CPC (CSV, XLSX, TXT, JSON o PDF). "
        "Solo se almacenan código y descripción; el tipo de contratación se elige en los módulos siguientes."
    )

    c1, c2 = st.columns([2, 1])
    with c1:
        archivo_cpc = st.file_uploader(
            "Subir archivo de códigos CPC",
            type=["csv", "xlsx", "xls", "txt", "json", "pdf"],
            key="cp_upload_cpc",
        )
    with c2:
        modo_cpc = st.radio(
            "Modo de carga",
            ["Combinar y actualizar", "Reemplazar catálogo completo"],
            key="cp_modo_cpc",
        )

    if archivo_cpc and st.button("Procesar catálogo CPC", type="primary", key="cp_btn_proc_cpc"):
        nuevos = parsear_cpc_desde_archivo(archivo_cpc)
        if not nuevos:
            st.error("No se detectaron códigos CPC válidos en el archivo.")
            if st.session_state.get("cp_cpc_last_error"):
                st.caption(st.session_state["cp_cpc_last_error"])
        else:
            if modo_cpc == "Reemplazar catálogo completo":
                guardar_catalogo_cpc(nuevos)
            else:
                actual = {c["codigo"]: c for c in cargar_catalogo_cpc()}
                for item in nuevos:
                    actual[item["codigo"]] = item
                guardar_catalogo_cpc(list(actual.values()))
            st.success(f"Catálogo CPC actualizado ({len(nuevos)} códigos procesados).")
            st.rerun()

    catalogo_actual = cargar_catalogo_cpc()
    st.markdown(f"**Códigos CPC disponibles ({len(catalogo_actual)})**")
    filtro_txt = st.text_input("Filtrar vista previa CPC", placeholder="Buscar código o palabra...", key="cp_filtro_cpc_prev")
    if filtro_txt.strip():
        q = filtro_txt.strip().lower()
        vista_cpc = [
            c for c in catalogo_actual if q in c["codigo"].lower() or q in c["descripcion"].lower()
        ]
    else:
        vista_cpc = catalogo_actual
    st.dataframe(vista_cpc, use_container_width=True, hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)

elif vista == "1. Proyecto y Actores":
    if not normas_activas:
        st.warning("Recomendación: carga primero la normativa vigente en '0. Repositorio Legal Vigente'.")
    st.markdown('<div class="epro-card">', unsafe_allow_html=True)
    st.subheader("Ficha del Proyecto y Actores")
    st.text_area("Objeto de contratación", key="cp_objeto", height=90)

    ambitos = [
        "Planta Central",
        "Regional / Desconcentrada",
        "Dirección Provincial",
        "Dirección Distrital",
    ]
    c1, c2, c3 = st.columns(3)
    with c1:
        tipo_compra = st.selectbox(
            "Tipo de compra",
            TIPOS_CONTRATACION,
            index=TIPOS_CONTRATACION.index(st.session_state.get("cp_tipo_compra", "Bien")),
            key="cp_tipo_compra",
        )
    with c2:
        ambito_actual = st.session_state.get("cp_ambito", "Planta Central")
        st.selectbox(
            "Ámbito",
            ambitos,
            index=ambitos.index(ambito_actual) if ambito_actual in ambitos else 0,
            key="cp_ambito",
        )
    with c3:
        st.text_input(
            "Partida presupuestaria (ref. inicial)",
            key="cp_cpc_monto",
            placeholder="Ej. 530701 — Presupuesto referencial pendiente de estudio",
        )

    rec_col1, rec_col2 = st.columns([1.4, 2.6])
    with rec_col1:
        rec_opts = ["Solo recursos presentes", "Recursos presentes y plurianuales"]
        rec_actual = st.session_state.get("cp_tipo_recursos", "Solo recursos presentes")
        st.radio(
            "Disponibilidad de recursos",
            rec_opts,
            index=rec_opts.index(rec_actual) if rec_actual in rec_opts else 0,
            key="cp_tipo_recursos",
        )
    with rec_col2:
        st.text_input(
            "Detalle / certificación plurianual (si aplica)",
            key="cp_detalle_plurianual",
            placeholder="Ej. Años fiscales 2026–2027, dictamen MEF/finanzas...",
        )

    st.caption(
        "El presupuesto referencial no se fija al inicio: se calcula en el Módulo 2 mediante Estudio de Mercado o Simulación de Catálogo Electrónico."
    )

    render_selector_cpc_y_cantidades(tipo_compra, prefijo_key="ficha")

    if tipo_compra == "Bien":
        st.checkbox("Adquisición bajo Vigencia Tecnológica", key="cp_vigencia_tec")
        if st.session_state.get("cp_vigencia_tec"):
            st.text_input(
                "Justificación de vigencia tecnológica (garantía, soporte, obsolescencia)",
                key="cp_vigencia_detalle",
            )

    st.markdown("**Antecedentes y contratación anterior (para justificación comparativa)**")
    st.text_area(
        "Antecedente corto de la contratación",
        key="cp_antecedente_corto",
        height=80,
        placeholder="Ej. Continuidad operativa de insumos de oficina para atención al usuario...",
    )
    ant1, ant2 = st.columns(2)
    with ant1:
        doc_anterior = st.file_uploader(
            f"Cargar última orden de compra y/o contrato ({tipo_compra})",
            type=["pdf", "docx", "txt", "md"],
            key=f"cp_doc_anterior_upload_{_slug_tipo(tipo_compra)}",
        )
        if doc_anterior is not None:
            txt_ant = extraer_texto_archivo(doc_anterior)
            st.session_state["cp_texto_doc_anterior"] = txt_ant
            st.session_state["cp_nombre_doc_anterior"] = doc_anterior.name
            st.success(f"Documento anterior cargado: {doc_anterior.name}")
    with ant2:
        st.text_input(
            "Fecha de vencimiento / fin de contratación anterior",
            key="cp_venc_anterior",
            placeholder="Ej. 31/12/2026 o Vigencia agotada",
        )

    if st.session_state.get("cp_texto_doc_anterior"):
        with st.expander("Vista previa del texto extraído de la contratación anterior"):
            st.text(st.session_state["cp_texto_doc_anterior"][:2500])

    st.markdown("**Mejor valor por dinero**")
    v1, v2 = st.columns(2)
    with v1:
        st.checkbox("Solo precio más bajo / menor costo", key="cp_valor_precio")
    with v2:
        st.checkbox("Análisis de otros atributos de mejor valor por dinero", key="cp_valor_atributos")

    st.markdown("**Actores del expediente**")
    a1, a2 = st.columns(2)
    with a1:
        st.text_input("Unidad Requirente", key="cp_u_req")
        st.text_input("Gestor de Contratación", key="cp_gestor")
        st.text_input("Responsable Administrativo", key="cp_resp_adm")
    with a2:
        st.text_input("Administrador de Contrato u Orden sugerido", key="cp_admin_contrato")
        st.text_input("Máxima Autoridad / Delegado", key="cp_max_aut")
    st.markdown("</div>", unsafe_allow_html=True)

elif vista == "1.5 Modelos de Documentos":
    st.markdown('<div class="epro-card">', unsafe_allow_html=True)
    st.subheader("Modelos de Documentos Institucionales (por Tipo de Contratación)")
    st.caption(
        "Carga cada modelo una sola vez por tipo de contratación (Bien, Servicio, Obra o Consultoría). "
        "Cambiar el filtro de tipo o documento no mezcla ni sobrescribe archivos anteriores."
    )

    m_col1, m_col2 = st.columns([1.45, 2.0])
    with m_col1:
        tipo_contr_mod = st.selectbox(
            "Tipo de contratación",
            TIPOS_CONTRATACION,
            index=TIPOS_CONTRATACION.index(st.session_state.get("cp_tipo_compra", "Bien")),
            key="cp_tipo_modelo_contratacion",
        )
        tipo_mod = st.selectbox(
            "Tipo de documento",
            TIPOS_MODELO_DOCUMENTO,
            key=f"cp_tipo_modelo_sel_{_slug_tipo(tipo_contr_mod)}",
        )
        modelo_actual = obtener_modelo_guardado(modelos_meta, tipo_contr_mod, tipo_mod)
        combo_slug = f"{_slug_tipo(tipo_contr_mod)}_{hashlib.md5(tipo_mod.encode('utf-8')).hexdigest()[:8]}"

        if modelo_actual.get("archivo"):
            st.info(f"Modelo guardado para **{tipo_contr_mod}**: `{modelo_actual['archivo']}`")

        archivo_mod = st.file_uploader(
            f"Subir modelo para {tipo_contr_mod} (DOCX, PDF, XLSX, CSV, TXT, MD)",
            type=["docx", "pdf", "xlsx", "csv", "txt", "md"],
            key=f"cp_upload_modelo_doc_{combo_slug}",
        )
        notas_mod = st.text_area(
            "Estructura / secciones obligatorias o instrucciones adicionales",
            value=modelo_actual.get("estructura_texto", ""),
            height=150,
            key=f"cp_notas_modelo_doc_{combo_slug}",
        )
        if st.button("Guardar modelo de documento", type="primary", key=f"cp_btn_guardar_modelo_{combo_slug}"):
            carpeta_tipo = MODELOS_DOC_DIR / _slug_tipo(tipo_contr_mod)
            carpeta_tipo.mkdir(parents=True, exist_ok=True)
            nombre_archivo = modelo_actual.get("archivo", "")
            texto_extraido = modelo_actual.get("texto_extraido", "")

            if archivo_mod is not None:
                nombre_archivo = f"{combo_slug}_{archivo_mod.name}"
                (carpeta_tipo / nombre_archivo).write_bytes(bytes(archivo_mod.getbuffer()))
                texto_extraido = extraer_texto_archivo(archivo_mod)

            modelos_meta.setdefault(tipo_contr_mod, {})[tipo_mod] = {
                "tipo_contratacion": tipo_contr_mod,
                "archivo": nombre_archivo,
                "estructura_texto": notas_mod,
                "texto_extraido": texto_extraido,
                "actualizado_en": datetime.now().isoformat(timespec="seconds"),
            }
            guardar_modelos_meta(modelos_meta)
            st.session_state["cp_modelos_por_tipo"] = modelos_meta
            st.success(f"Modelo guardado para {tipo_contr_mod} — {tipo_mod}")
            st.rerun()

    with m_col2:
        st.markdown(f"**Estado de modelos configurados ({tipo_contr_mod})**")
        resumen = []
        for t in TIPOS_MODELO_DOCUMENTO:
            info = obtener_modelo_guardado(modelos_meta, tipo_contr_mod, t)
            resumen.append(
                {
                    "Tipo": tipo_contr_mod,
                    "Documento": t,
                    "Archivo": info.get("archivo") or "—",
                    "Estado": "Configurada" if (info.get("estructura_texto") or info.get("texto_extraido")) else "Pendiente",
                }
            )
        st.dataframe(resumen, use_container_width=True, hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)

elif vista == "2. Módulos Art. 17 RGLOSNCP":
    st.markdown('<div class="epro-card">', unsafe_allow_html=True)
    st.subheader("Módulos por Proceso — Art. 17 RGLOSNCP")
    proceso = st.selectbox(
        "Selecciona el proceso de contratación",
        list(PROCESOS_RGLOSNCP.keys()),
        key="cp_proceso_sel",
    )
    slug = hashlib.md5(proceso.encode()).hexdigest()[:8]

    st.markdown("**Configuración inicial del proceso (Tipo de compra, recursos, CPC, cantidades y antecedentes)**")
    p1, p2, p3 = st.columns([1.2, 1.4, 1.4])
    with p1:
        tipo_proc = st.selectbox(
            "Tipo de compra del proceso",
            TIPOS_CONTRATACION,
            index=TIPOS_CONTRATACION.index(st.session_state.get("cp_tipo_compra", "Bien")),
            key=f"cp_tipo_proc_{slug}",
        )
        st.session_state["cp_tipo_compra"] = tipo_proc
    with p2:
        rec_opts = ["Solo recursos presentes", "Recursos presentes y plurianuales"]
        rec_actual = st.session_state.get("cp_tipo_recursos", "Solo recursos presentes")
        rec_proc = st.radio(
            "Recursos",
            rec_opts,
            index=rec_opts.index(rec_actual) if rec_actual in rec_opts else 0,
            key=f"cp_rec_proc_{slug}",
        )
        st.session_state["cp_tipo_recursos"] = rec_proc
    with p3:
        venc_proc = st.text_input(
            "Fecha de vencimiento contratación anterior",
            value=st.session_state.get("cp_venc_anterior", ""),
            key=f"cp_venc_proc_{slug}",
        )
        st.session_state["cp_venc_anterior"] = venc_proc

    items_cpc, subtotal_cpc = render_selector_cpc_y_cantidades(tipo_proc, prefijo_key=f"proc_{slug}")
    if subtotal_cpc > 0:
        st.info(f"Estimación previa calculada de CPC seleccionados: ${subtotal_cpc:,.2f}")

    presupuesto_ref, origen_ref, etapa_ref = render_presupuesto_por_etapa(proceso, slug, subtotal_cpc)

    ant_col1, ant_col2 = st.columns(2)
    with ant_col1:
        antecedente_proc = st.text_area(
            "Antecedente corto de la contratación",
            value=st.session_state.get("cp_antecedente_corto", ""),
            height=80,
            key=f"cp_ant_proc_{slug}",
        )
        st.session_state["cp_antecedente_corto"] = antecedente_proc
    with ant_col2:
        doc_ant_proc = st.file_uploader(
            f"Última orden de compra / contrato ({tipo_proc}, opcional)",
            type=["pdf", "docx", "txt", "md"],
            key=f"cp_doc_ant_proc_{slug}_{_slug_tipo(tipo_proc)}",
        )
        if doc_ant_proc is not None:
            carpeta_exp = EXPEDIENTES_DIR / _slug_tipo(tipo_proc)
            carpeta_exp.mkdir(parents=True, exist_ok=True)
            (carpeta_exp / f"{slug}_{doc_ant_proc.name}").write_bytes(bytes(doc_ant_proc.getbuffer()))
            st.session_state["cp_texto_doc_anterior"] = extraer_texto_archivo(doc_ant_proc)
            st.session_state["cp_nombre_doc_anterior"] = doc_ant_proc.name
            st.success(f"Cargado para {tipo_proc}: {doc_ant_proc.name}")

    st.markdown("**Botonera ordenada de documentos**")
    botones = PROCESOS_RGLOSNCP[proceso]
    cols = st.columns(2)
    doc_activo_key = f"{proceso}::{botones[0]}"
    st.session_state.setdefault("cp_doc_sel_por_tipo", {t: f"{proceso}::{botones[0]}" for t in TIPOS_CONTRATACION})
    doc_activo_key = st.session_state["cp_doc_sel_por_tipo"].get(tipo_proc, doc_activo_key)

    for idx, doc_nombre in enumerate(botones):
        with cols[idx % 2]:
            if st.button(doc_nombre, key=f"btn_{slug}_{_slug_tipo(tipo_proc)}_{idx}", use_container_width=True):
                st.session_state["cp_doc_sel_por_tipo"][tipo_proc] = f"{proceso}::{doc_nombre}"
                doc_activo_key = f"{proceso}::{doc_nombre}"

    sel_proceso, sel_doc = (
        doc_activo_key.split("::", 1)
        if "::" in doc_activo_key
        else (proceso, botones[0])
    )
    doc_slug = hashlib.md5(f"{tipo_proc}::{doc_activo_key}".encode("utf-8")).hexdigest()[:10]
    st.divider()
    st.subheader(f"Generador ({tipo_proc}): {sel_doc}")

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        modelo_inst = st.file_uploader(
            f"Opcional: sobrescribir modelo solo para este documento ({tipo_proc})",
            type=["docx", "pdf", "txt", "md"],
            key=f"cp_modelo_{doc_slug}",
        )
        if modelo_inst:
            carpeta_plant = PLANTILLAS_DIR / _slug_tipo(tipo_proc)
            carpeta_plant.mkdir(parents=True, exist_ok=True)
            (carpeta_plant / f"{doc_slug}_{modelo_inst.name}").write_bytes(bytes(modelo_inst.getbuffer()))
            st.success(f"Modelo guardado para {tipo_proc}: {modelo_inst.name}")
    with col_m2:
        guia_previa = st.file_uploader(
            f"Opcional: cargar documento anterior como guía ({tipo_proc})",
            type=["docx", "pdf", "txt", "md"],
            key=f"cp_guia_{doc_slug}",
        )

    objeto_doc = st.text_input(
        "Objeto de contratación para este documento",
        value=st.session_state.get("cp_objeto", ""),
        key=f"cp_obj_doc_{doc_slug}",
    )

    tipo_mod_asociado = mapear_tipo_documento_a_modelo(sel_doc, tipo_proc)
    modelo_guardado = obtener_modelo_guardado(modelos_meta, tipo_proc, tipo_mod_asociado)
    st.caption(
        f"Modelo institucional asociado (**{tipo_proc}**): **{tipo_mod_asociado}** "
        f"({modelo_guardado.get('archivo') or 'estructura base'})"
    )

    criterio_txt = []
    if st.session_state.get("cp_valor_precio"):
        criterio_txt.append("precio más bajo / menor costo")
    if st.session_state.get("cp_valor_atributos"):
        criterio_txt.append("otros atributos de mejor valor por dinero")
    criterio_final = " y ".join(criterio_txt) if criterio_txt else "por definir según normativa aplicable"

    vig_txt = "No aplica"
    if tipo_proc == "Bien":
        vig_txt = "Sí" if st.session_state.get("cp_vigencia_tec") else "No"

    docs_tipo = st.session_state.setdefault("cp_docs_por_tipo", {t: {} for t in TIPOS_CONTRATACION}).setdefault(tipo_proc, {})

    if st.button("Redactar documento justificado", type="primary", key=f"gen_{doc_slug}"):
        normas_ref = (
            ", ".join(p.name for p in normas_activas)
            if normas_activas
            else "Normativa vigente cargada por el usuario"
        )
        lineas_cpc = (
            "\n".join(
                f"  - CPC {x['codigo']} | {x['descripcion']} | Cant: {x['cantidad']:g} | Est. previa: ${x['subtotal']:,.2f}"
                for x in items_cpc
            )
            if items_cpc
            else "  - Sin códigos CPC seleccionados"
        )
        justificacion_comp = construir_justificacion_comparativa(
            objeto=objeto_doc,
            antecedente_corto=st.session_state.get("cp_antecedente_corto", ""),
            texto_anterior=st.session_state.get("cp_texto_doc_anterior", ""),
            items_cpc=items_cpc,
            fecha_venc_prev=st.session_state.get("cp_venc_anterior", ""),
        )
        ref_fijado = float(st.session_state.get("cp_presupuesto_referencial") or 0.0)
        monto_doc = ref_fijado if ref_fijado > 0 else presupuesto_ref
        origen_doc = st.session_state.get("cp_origen_presupuesto") if ref_fijado > 0 else origen_ref
        fundamento_norm = extraer_fundamento_normativo_relevante(tipo_mod_asociado)
        estructura_modelo_txt = (
            modelo_guardado.get("estructura_texto")
            or modelo_guardado.get("texto_extraido", "")[:1200]
            or "Aplicar estructura estándar del modelo institucional."
        )
        recursos_txt = st.session_state.get("cp_tipo_recursos", "Solo recursos presentes")
        detalle_pluri = st.session_state.get("cp_detalle_plurianual", "").strip()

        borrador = f"""MEMORANDO / DOCUMENTO: {sel_doc.upper()}
MODELO APLICADO: {tipo_mod_asociado} ({tipo_proc})
ENTIDAD CONTRATANTE: {st.session_state.get("cp_entidad") or "[Entidad Contratante]"}
ÁMBITO: {st.session_state.get("cp_ambito") or "Planta Central"}
PROCESO (ART. 17 RGLOSNCP): {proceso}
TIPO DE COMPRA: {tipo_proc} | VIGENCIA TECNOLÓGICA: {vig_txt}
RECURSOS: {recursos_txt}{f" ({detalle_pluri})" if detalle_pluri else ""}
OBJETO DE CONTRATACIÓN: {objeto_doc or "[Ingresar objeto de contratación]"}
CRITERIO MEJOR VALOR POR DINERO: {criterio_final}
NORMATIVA VIGENTE DE REFERENCIA: {normas_ref}
CONTRATACIÓN ANTERIOR ADJUNTA: {st.session_state.get("cp_nombre_doc_anterior") or "No adjunta"}
MODELO INSTITUCIONAL: {modelo_inst.name if modelo_inst else (modelo_guardado.get("archivo") or "Redacción base conforme normativa vigente")}
DOCUMENTO GUÍA PREVIO: {guia_previa.name if guia_previa else "No adjunto"}

1. ANTECEDENTES Y JUSTIFICACIÓN COMPARATIVA
{justificacion_comp}

2. FUNDAMENTO NORMATIVO VINCULADO (REPOSITORIO LEGAL)
{fundamento_norm}

3. ESTRUCTURA DEL MODELO INSTITUCIONAL
{estructura_modelo_txt}

4. DETALLE CPC, CANTIDADES Y PRESUPUESTO REFERENCIAL
{lineas_cpc}
- Estimación previa CPC: ${subtotal_cpc:,.2f}
- Partida presupuestaria / Ref. inicial: {st.session_state.get("cp_cpc_monto") or "Por registrar"}
- Presupuesto Referencial ({etapa_ref}): ${monto_doc:,.2f}
- Sustento del presupuesto: {origen_doc}
- Análisis de valor por dinero: {criterio_final}.

5. RESPONSABLES Y FIRMAS
- Unidad Requirente: {st.session_state.get("cp_u_req") or "Por asignar"}
- Gestor de Contratación: {st.session_state.get("cp_gestor") or "Por asignar"}
- Responsable Administrativo: {st.session_state.get("cp_resp_adm") or "Por asignar"}
- Administrador de Contrato / Orden sugerido: {st.session_state.get("cp_admin_contrato") or "Por asignar"}
- Máxima Autoridad / Delegado: {st.session_state.get("cp_max_aut") or "Por asignar"}
"""
        docs_tipo[doc_activo_key] = borrador
        st.session_state["cp_docs_generados"] = docs_tipo

    texto_doc = docs_tipo.get(doc_activo_key, "")
    if texto_doc:
        editado = st.text_area("Borrador editable", value=texto_doc, height=340, key=f"area_{doc_slug}")
        docs_tipo[doc_activo_key] = editado

        cuerpo_html = "<br>".join(
            re.sub(r"&", "&amp;", ln).replace("<", "&lt;").replace(">", "&gt;")
            for ln in editado.splitlines()
        )
        membrete_html = (
            f'<img src="{img_inst_uri}" alt="Imagen institucional" />'
            if img_inst_uri
            else (f'<img src="{logo_uri}" alt="Logo E-PRO" />' if logo_uri else "<strong>E-PRO</strong>")
        )
        st.markdown(
            f"""
            <div class="epro-doc-preview">
                <div class="epro-doc-header">
                    <div>{membrete_html}</div>
                    <div style="text-align:right;font-size:0.84rem;color:#5C626E;">
                        <strong>{st.session_state.get("cp_entidad") or "Entidad Contratante"}</strong><br>
                        <span>{sel_doc} ({tipo_proc})</span>
                    </div>
                </div>
                <div style="font-size:0.94rem;line-height:1.55;">{cuerpo_html}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        d1, d2, d3 = st.columns(3)
        with d1:
            st.download_button(
                "Descargar documento (.txt)",
                data=editado.encode("utf-8"),
                file_name=f"{sel_doc[:40].replace(' ', '_')}_{_slug_tipo(tipo_proc)}.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with d2:
            docx_bytes = generar_docx_bytes(
                titulo=sel_doc,
                entidad=st.session_state.get("cp_entidad", ""),
                texto_documento=editado,
                img_inst_path=img_inst_activa,
                logo_epro_path=logo_epro,
            )
            if docx_bytes:
                st.download_button(
                    "Descargar con imagen acoplada (.docx)",
                    data=docx_bytes,
                    file_name=f"{sel_doc[:40].replace(' ', '_')}_{_slug_tipo(tipo_proc)}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                )
            else:
                st.caption("Instala `python-docx` en `requirements.txt` para exportar `.docx` con imagen incrustada.")
        with d3:
            ref_fijado = float(st.session_state.get("cp_presupuesto_referencial") or 0.0)
            excel_bytes, excel_mime = generar_excel_orden_compra_correspondencia(
                entidad=st.session_state.get("cp_entidad", ""),
                objeto=objeto_doc,
                tipo_recursos=st.session_state.get("cp_tipo_recursos", "Solo recursos presentes"),
                items_cpc=items_cpc,
                monto_ref=ref_fijado if ref_fijado > 0 else presupuesto_ref,
            )
            ext_excel = "xlsx" if "spreadsheetml" in excel_mime else "csv"
            st.download_button(
                f"Orden compra corr. (.{ext_excel})",
                data=excel_bytes,
                file_name=f"orden_compra_correspondencia_{_slug_tipo(tipo_proc)}.{ext_excel}",
                mime=excel_mime,
                use_container_width=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

else:
    st.markdown('<div class="epro-card">', unsafe_allow_html=True)
    st.subheader("Respaldo y Restauración del Sistema")
    st.caption(
        "Descarga un ZIP con tu estado, catálogo CPC, modelos institucionales por tipo, proyectos guardados, expedientes y branding. "
        "Ideal para cerrar sesión en Streamlit Cloud o migrar entre clientes."
    )

    zip_bytes = construir_respaldo_zip()
    nombre_zip = f"respaldo_contratacion_{datetime.now().strftime('%Y%m%d_%H%M')}.zip"
    st.download_button(
        "Descargar respaldo completo (.zip)",
        data=zip_bytes,
        file_name=nombre_zip,
        mime="application/zip",
        type="primary",
        use_container_width=True,
    )

    st.divider()
    archivo_rest = st.file_uploader(
        "Subir respaldo (.zip) para restaurar",
        type=["zip"],
        key="cp_upload_backup_zip",
    )
    confirmar = st.checkbox(
        "Confirmo que deseo sobrescribir el estado actual con este respaldo",
        key="cp_confirm_restore",
    )
    if archivo_rest and st.button("Restaurar respaldo", disabled=not confirmar, key="cp_btn_restore"):
        ok, msg = restaurar_respaldo_zip(archivo_rest)
        if ok:
            st.success(msg)
            st.rerun()
        else:
            st.error(msg)
    st.markdown("</div>", unsafe_allow_html=True)
