from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import re
import streamlit as st

st.set_page_config(page_title="Contratación Pública", layout="wide")

BASE_DIR = Path(__file__).parent
NORMATIVA_VIGENTE = BASE_DIR / "data" / "normativa" / "vigente"
NORMATIVA_HIST = BASE_DIR / "data" / "normativa" / "historico"
CPC_DIR = BASE_DIR / "data" / "cpc"
CPC_HIST = CPC_DIR / "historico"
PLANTILLAS_DIR = BASE_DIR / "data" / "plantillas"
EXPEDIENTES_DIR = BASE_DIR / "data" / "expedientes"

for d in (
    NORMATIVA_VIGENTE,
    NORMATIVA_HIST,
    CPC_DIR,
    CPC_HIST,
    PLANTILLAS_DIR,
    EXPEDIENTES_DIR,
):
    d.mkdir(parents=True, exist_ok=True)

CPC_STORE = CPC_DIR / "catalogo_cpc.json"

CPC_BASE_EJEMPLO = [
    {"codigo": "452100000", "descripcion": "Obras de construcción de edificios", "tipo": "Obra"},
    {"codigo": "482110011", "descripcion": "Equipos de cómputo y estaciones de trabajo", "tipo": "Bien"},
    {"codigo": "482200012", "descripcion": "Suministros de oficina y papelería", "tipo": "Bien"},
    {"codigo": "621110011", "descripcion": "Servicios de limpieza y mantenimiento de instalaciones", "tipo": "Servicio"},
    {"codigo": "831110011", "descripcion": "Servicios de consultoría administrativa y financiera", "tipo": "Consultoría"},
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


def normalizar_tipo_cpc(valor: str) -> str:
    txt = (valor or "").strip().lower()
    if "obra" in txt:
        return "Obra"
    if "consult" in txt:
        return "Consultoría"
    if "serv" in txt:
        return "Servicio"
    return "Bien"


def cargar_catalogo_cpc() -> list[dict]:
    if not CPC_STORE.exists():
        CPC_STORE.write_text(json.dumps(CPC_BASE_EJEMPLO, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        data = json.loads(CPC_STORE.read_text(encoding="utf-8"))
        if isinstance(data, list) and data:
            return data
    except Exception:
        pass
    return list(CPC_BASE_EJEMPLO)


def guardar_catalogo_cpc(registros: list[dict]) -> None:
    if CPC_STORE.exists():
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        (CPC_HIST / f"catalogo_cpc_{ts}.json").write_text(
            CPC_STORE.read_text(encoding="utf-8"), encoding="utf-8"
        )
    CPC_STORE.write_text(json.dumps(registros, ensure_ascii=False, indent=2), encoding="utf-8")


def extraer_texto_archivo(uploaded_file) -> str:
    if uploaded_file is None:
        return ""
    nombre = uploaded_file.name.lower()
    raw = bytes(uploaded_file.getbuffer())

    if nombre.endswith((".txt", ".md", ".csv", ".json")):
        for enc in ("utf-8-sig", "utf-8", "latin-1"):
            try:
                return raw.decode(enc)
            except UnicodeDecodeError:
                continue
        return raw.decode("utf-8", errors="ignore")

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


def parsear_cpc_desde_archivo(uploaded_file, tipo_por_defecto: str = "Bien") -> list[dict]:
    nombre = uploaded_file.name.lower()
    raw = bytes(uploaded_file.getbuffer())
    encontrados: list[dict] = []

    if nombre.endswith((".xlsx", ".xls")):
        try:
            import openpyxl  # type: ignore

            wb = openpyxl.load_workbook(io.BytesIO(raw), data_only=True)
            ws = wb.active
            for i, row in enumerate(ws.iter_rows(values_only=True)):
                vals = [str(c).strip() if c is not None else "" for c in row]
                if not any(vals):
                    continue
                if i == 0 and any("cpc" in v.lower() or "código" in v.lower() for v in vals):
                    continue
                cod = re.sub(r"\D", "", vals[0])
                desc = vals[1] if len(vals) > 1 and vals[1] else "Sin descripción"
                tipo = normalizar_tipo_cpc(vals[2]) if len(vals) > 2 and vals[2] else tipo_por_defecto
                if len(cod) >= 5:
                    encontrados.append({"codigo": cod, "descripcion": desc, "tipo": tipo})
            return encontrados
        except Exception:
            pass

    texto = extraer_texto_archivo(uploaded_file)
    for linea in texto.splitlines():
        limpia = linea.strip()
        if not limpia:
            continue
        if limpia.lower().startswith(("codigo,", "código,", "cpc,", "codigo;", "cpc;")):
            continue
        sep = ";" if ";" in limpia else ("\t" if "\t" in limpia else ",")
        partes = [p.strip().strip('"') for p in limpia.split(sep)] if sep in limpia else [limpia]
        cod_match = re.search(r"\b\d{5,12}\b", partes[0] if partes else limpia)
        if not cod_match:
            cod_match = re.search(r"\b\d{7,12}\b", limpia)
        if cod_match:
            codigo = cod_match.group(0)
            if len(partes) >= 2:
                desc = partes[1] or "Sin descripción"
                tipo = normalizar_tipo_cpc(partes[2]) if len(partes) >= 3 else tipo_por_defecto
            else:
                desc = limpia.replace(codigo, "").strip(" -–—|:/") or "Sin descripción"
                tipo = tipo_por_defecto
            encontrados.append({"codigo": codigo, "descripcion": desc, "tipo": tipo})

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


def render_selector_cpc_y_cantidades(tipo_compra: str, prefijo_key: str) -> tuple[list[dict], float]:
    catalogo = cargar_catalogo_cpc()
    filtrados = [c for c in catalogo if normalizar_tipo_cpc(c.get("tipo", "Bien")) == tipo_compra]
    disponibles = filtrados if filtrados else catalogo

    if not filtrados and catalogo:
        st.caption(f"No hay CPC etiquetados específicamente como '{tipo_compra}'; se muestra el catálogo general cargado.")

    etiquetas = {f"{c['codigo']} — {c['descripcion']}": c for c in disponibles}
    seleccion_key = f"{prefijo_key}_cpc_sel"
    prev_sel = st.session_state.get("cp_cpc_seleccion", [])
    valid_defaults = [k for k in prev_sel if k in etiquetas]

    seleccion = st.multiselect(
        f"Códigos CPC SERCOP (búsqueda por código o descripción — Tipo: {tipo_compra})",
        options=list(etiquetas.keys()),
        default=valid_defaults,
        key=selection_key,
        placeholder="Escribe un código CPC o palabra clave...",
    )
    st.session_state["cp_cpc_seleccion"] = seleccion

    cantidades_prev = st.session_state.get("cp_cpc_cantidades", {})
    precios_prev = st.session_state.get("cp_cpc_precios", {})
    items_resultado: list[dict] = []
    subtotal_total = 0.0

    if seleccion:
        st.markdown("**Cantidades por código CPC seleccionado**")
        for idx, etiqueta in enumerate(seleccion):
            info = etiquetas[etiqueta]
            cod = info["codigo"]
            col_a, col_b, col_c, col_d = st.columns([3, 1.2, 1.2, 1.2])
            with col_a:
                st.write(f"`{cod}` — {info['descripcion']}")
            with col_b:
                cant = st.number_input(
                    "Cantidad",
                    min_value=0.0,
                    value=float(cantidades_prev.get(cod, 1.0)),
                    step=1.0,
                    key=f"{prefijo_key}_cant_{cod}_{idx}",
                )
            with col_c:
                p_unit = st.number_input(
                    "V. unit. ref. ($)",
                    min_value=0.0,
                    value=float(precios_prev.get(cod, 0.0)),
                    step=0.01,
                    key=f"{prefijo_key}_punit_{cod}_{idx}",
                )
            with col_d:
                sub = cant * p_unit
                subtotal_total += sub
                st.metric("Subtotal", f"${sub:,.2f}")

            cantidades_prev[cod] = cant
            precios_prev[cod] = p_unit
            items_resultado.append(
                {
                    "codigo": cod,
                    "descripcion": info["descripcion"],
                    "tipo": info.get("tipo", tipo_compra),
                    "cantidad": cant,
                    "precio_unitario": p_unit,
                    "subtotal": sub,
                }
            )

        st.session_state["cp_cpc_cantidades"] = cantidades_prev
        st.session_state["cp_cpc_precios"] = precios_prev
        st.session_state["cp_cpc_items"] = items_resultado
    else:
        st.session_state["cp_cpc_items"] = []

    return items_resultado, subtotal_total


st.session_state.setdefault("cp_entidad", "")
st.session_state.setdefault("cp_docs_generados", {})
st.session_state.setdefault("cp_tipo_compra", "Bien")
st.session_state.setdefault("cp_cpc_seleccion", [])
st.session_state.setdefault("cp_cpc_cantidades", {})
st.session_state.setdefault("cp_cpc_precios", {})
st.session_state.setdefault("cp_cpc_items", [])
st.session_state.setdefault("cp_texto_doc_anterior", "")
st.session_state.setdefault("cp_nombre_doc_anterior", "")

with st.sidebar:
    st.title("Contratación Pública")
    st.session_state["cp_entidad"] = st.text_input(
        "Entidad contratante",
        value=st.session_state["cp_entidad"],
        placeholder="Nombre del cliente / entidad",
        key="cp_entidad_input",
    )
    vista = st.radio(
        "Flujo",
        [
            "0. Repositorio Legal Vigente",
            "0.5 Catálogo CPC SERCOP",
            "1. Proyecto y Actores",
            "2. Módulos Art. 17 RGLOSNCP",
        ],
        key="cp_vista",
    )

normas_activas = [p for p in sorted(NORMATIVA_VIGENTE.glob("*")) if p.name != ".gitkeep"]

if vista == "0. Repositorio Legal Vigente":
    st.header("Repositorio Legal Vigente (Previo obligatorio)")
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
        st.subheader("Normativa activa")
        for p in normas_activas:
            st.write(f"- `{p.name}`")
    else:
        st.warning("Aún no hay normativa cargada. Súbela aquí antes de generar documentos oficiales.")

elif vista == "0.5 Catálogo CPC SERCOP":
    st.header("Catálogo CPC SERCOP")
    st.caption(
        "Carga o reemplaza el listado oficial de códigos CPC (CSV, XLSX, TXT, JSON o PDF). "
        "Formato recomendado: codigo,descripcion,tipo (Bien / Servicio / Obra / Consultoría)."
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
        tipo_def_cpc = st.selectbox(
            "Tipo por defecto (si el archivo no trae columna tipo)",
            ["Bien", "Servicio", "Obra", "Consultoría"],
            key="cp_tipo_def_cpc",
        )

    if archivo_cpc and st.button("Procesar catálogo CPC", type="primary", key="cp_btn_proc_cpc"):
        nuevos = parsear_cpc_desde_archivo(archivo_cpc, tipo_por_defecto=tipo_def_cpc)
        if not nuevos:
            st.error("No se detectaron códigos CPC válidos en el archivo.")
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
    st.subheader(f"Códigos CPC disponibles ({len(catalogo_actual)})")
    filtro_txt = st.text_input("Filtrar vista previa CPC", placeholder="Buscar código o palabra...", key="cp_filtro_cpc_prev")
    if filtro_txt.strip():
        q = filtro_txt.strip().lower()
        vista_cpc = [
            c for c in catalogo_actual if q in c["codigo"].lower() or q in c["descripcion"].lower()
        ]
    else:
        vista_cpc = catalogo_actual
    st.dataframe(vista_cpc, use_container_width=True, hide_index=True)

elif vista == "1. Proyecto y Actores":
    if not normas_activas:
        st.warning("Recomendación: carga primero la normativa vigente en '0. Repositorio Legal Vigente'.")
    st.header("Ficha del Proyecto y Actores")
    st.text_area("Objeto de contratación", key="cp_objeto", height=90)

    c1, c2, c3 = st.columns(3)
    with c1:
        tipo_compra = st.selectbox(
            "Tipo de compra",
            ["Bien", "Servicio", "Obra", "Consultoría"],
            index=["Bien", "Servicio", "Obra", "Consultoría"].index(st.session_state.get("cp_tipo_compra", "Bien")),
            key="cp_tipo_compra",
        )
    with c2:
        st.selectbox("Ámbito", ["Planta Central", "Regional / Desconcentrada"], key="cp_ambito")
    with c3:
        st.text_input("Presupuesto referencial / Partida", key="cp_cpc_monto")

    render_selector_cpc_y_cantidades(tipo_compra, prefijo_key="ficha")

    if tipo_compra == "Bien":
        st.checkbox("Adquisición bajo Vigencia Tecnológica", key="cp_vigencia_tec")
        if st.session_state.get("cp_vigencia_tec"):
            st.text_input(
                "Justificación de vigencia tecnológica (garantía, soporte, obsolescencia)",
                key="cp_vigencia_detalle",
            )

    st.subheader("Antecedentes y contratación anterior (para justificación comparativa)")
    st.text_area(
        "Antecedente corto de la contratación",
        key="cp_antecedente_corto",
        height=80,
        placeholder="Ej. Continuidad operativa de insumos de oficina para atención al usuario...",
    )
    ant1, ant2 = st.columns(2)
    with ant1:
        doc_anterior = st.file_uploader(
            "Cargar última orden de compra y/o contrato (PDF, DOCX, TXT, MD)",
            type=["pdf", "docx", "txt", "md"],
            key="cp_doc_anterior_upload",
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

    st.subheader("Mejor valor por dinero")
    v1, v2 = st.columns(2)
    with v1:
        st.checkbox("Solo precio más bajo / menor costo", key="cp_valor_precio")
    with v2:
        st.checkbox("Análisis de otros atributos de mejor valor por dinero", key="cp_valor_atributos")

    st.subheader("Actores del expediente")
    a1, a2 = st.columns(2)
    with a1:
        st.text_input("Unidad Requirente", key="cp_u_req")
        st.text_input("Gestor de Contratación", key="cp_gestor")
        st.text_input("Responsable Administrativo", key="cp_resp_adm")
    with a2:
        st.text_input("Administrador de Contrato u Orden sugerido", key="cp_admin_contrato")
        st.text_input("Máxima Autoridad / Delegado", key="cp_max_aut")

else:
    st.header("Módulos por Proceso — Art. 17 RGLOSNCP")
    proceso = st.selectbox(
        "Selecciona el proceso de contratación",
        list(PROCESOS_RGLOSNCP.keys()),
        key="cp_proceso_sel",
    )
    slug = hashlib.md5(proceso.encode()).hexdigest()[:8]

    st.subheader("Configuración inicial del proceso (Tipo de compra, CPC, cantidades y antecedentes)")
    p1, p2 = st.columns(2)
    with p1:
        tipo_proc = st.selectbox(
            "Tipo de compra del proceso",
            ["Bien", "Servicio", "Obra", "Consultoría"],
            index=["Bien", "Servicio", "Obra", "Consultoría"].index(st.session_state.get("cp_tipo_compra", "Bien")),
            key=f"cp_tipo_proc_{slug}",
        )
        st.session_state["cp_tipo_compra"] = tipo_proc
    with p2:
        venc_proc = st.text_input(
            "Fecha de vencimiento contratación anterior",
            value=st.session_state.get("cp_venc_anterior", ""),
            key=f"cp_venc_proc_{slug}",
        )
        st.session_state["cp_venc_anterior"] = venc_proc

    items_cpc, subtotal_cpc = render_selector_cpc_y_cantidades(tipo_proc, prefijo_key=f"proc_{slug}")
    if subtotal_cpc > 0:
        st.info(f"Subtotal referencial calculado de CPC seleccionados: ${subtotal_cpc:,.2f}")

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
            "Última orden de compra / contrato (opcional)",
            type=["pdf", "docx", "txt", "md"],
            key=f"cp_doc_ant_proc_{slug}",
        )
        if doc_ant_proc is not None:
            st.session_state["cp_texto_doc_anterior"] = extraer_texto_archivo(doc_ant_proc)
            st.session_state["cp_nombre_doc_anterior"] = doc_ant_proc.name
            st.success(f"Cargado: {doc_ant_proc.name}")

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        modelo_inst = st.file_uploader(
            "Cargar/arrastrar modelo institucional para este módulo",
            type=["docx", "pdf", "txt", "md"],
            key=f"cp_modelo_{slug}",
        )
        if modelo_inst:
            (PLANTILLAS_DIR / f"{slug}_{modelo_inst.name}").write_bytes(modelo_inst.getbuffer())
            st.success(f"Modelo guardado: {modelo_inst.name}")
    with col_m2:
        guia_previa = st.file_uploader(
            "Opcional: cargar documento anterior como guía",
            type=["docx", "pdf", "txt", "md"],
            key=f"cp_guia_{slug}",
        )

    objeto_doc = st.text_input(
        "Objeto de contratación para este documento",
        value=st.session_state.get("cp_objeto", ""),
        key=f"cp_obj_doc_{slug}",
    )

    st.subheader("Botonera ordenada de documentos")
    botones = PROCESOS_RGLOSNCP[proceso]
    cols = st.columns(2)
    doc_activo_key = f"{proceso}::{botones[0]}"
    st.session_state.setdefault("cp_doc_sel", doc_activo_key)

    for idx, doc_nombre in enumerate(botones):
        with cols[idx % 2]:
            if st.button(doc_nombre, key=f"btn_{slug}_{idx}", use_container_width=True):
                st.session_state["cp_doc_sel"] = f"{proceso}::{doc_nombre}"

    sel_proceso, sel_doc = (
        st.session_state["cp_doc_sel"].split("::", 1)
        if "::" in st.session_state["cp_doc_sel"]
        else (proceso, botones[0])
    )
    st.divider()
    st.subheader(f"Generador: {sel_doc}")

    criterio_txt = []
    if st.session_state.get("cp_valor_precio"):
        criterio_txt.append("precio más bajo / menor costo")
    if st.session_state.get("cp_valor_atributos"):
        criterio_txt.append("otros atributos de mejor valor por dinero")
    criterio_final = " y ".join(criterio_txt) if criterio_txt else "por definir según normativa aplicable"

    vig_txt = "No aplica"
    if st.session_state.get("cp_tipo_compra") == "Bien":
        vig_txt = "Sí" if st.session_state.get("cp_vigencia_tec") else "No"

    if st.button("Redactar documento justificado", type="primary", key=f"gen_{slug}"):
        normas_ref = (
            ", ".join(p.name for p in normas_activas)
            if normas_activas
            else "Normativa vigente cargada por el usuario"
        )
        lineas_cpc = (
            "\n".join(
                f"  - CPC {x['codigo']} | {x['descripcion']} | Cant: {x['cantidad']:g} | Subt: ${x['subtotal']:,.2f}"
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

        borrador = f"""MEMORANDO / DOCUMENTO: {sel_doc.upper()}
ENTIDAD CONTRATANTE: {st.session_state.get("cp_entidad") or "[Entidad Contratante]"}
PROCESO (ART. 17 RGLOSNCP): {proceso}
TIPO DE COMPRA: {st.session_state.get("cp_tipo_compra", "Bien")} | VIGENCIA TECNOLÓGICA: {vig_txt}
OBJETO DE CONTRATACIÓN: {objeto_doc or "[Ingresar objeto de contratación]"}
CRITERIO MEJOR VALOR POR DINERO: {criterio_final}
NORMATIVA VIGENTE DE REFERENCIA: {normas_ref}
CONTRATACIÓN ANTERIOR ADJUNTA: {st.session_state.get("cp_nombre_doc_anterior") or "No adjunta"}
MODELO INSTITUCIONAL: {modelo_inst.name if modelo_inst else "Redacción base conforme normativa vigente"}
DOCUMENTO GUÍA PREVIO: {guia_previa.name if guia_previa else "No adjunto"}

1. ANTECEDENTES Y JUSTIFICACIÓN COMPARATIVA
{justificacion_comp}

2. DETALLE CPC Y CANTIDADES REQUERIDAS
{lineas_cpc}
- Subtotal referencial calculado: ${subtotal_cpc:,.2f}
- Referencia CPC / Presupuesto: {st.session_state.get("cp_cpc_monto") or "Por registrar"}
- Análisis de valor por dinero: {criterio_final}.

3. RESPONSABLES Y FIRMAS
- Unidad Requirente: {st.session_state.get("cp_u_req") or "Por asignar"}
- Gestor de Contratación: {st.session_state.get("cp_gestor") or "Por asignar"}
- Responsable Administrativo: {st.session_state.get("cp_resp_adm") or "Por asignar"}
- Administrador de Contrato / Orden sugerido: {st.session_state.get("cp_admin_contrato") or "Por asignar"}
- Máxima Autoridad / Delegado: {st.session_state.get("cp_max_aut") or "Por asignar"}
"""
        st.session_state["cp_docs_generados"][st.session_state["cp_doc_sel"]] = borrador

    texto_doc = st.session_state["cp_docs_generados"].get(st.session_state["cp_doc_sel"], "")
    if texto_doc:
        editado = st.text_area("Borrador editable", value=texto_doc, height=380, key=f"area_{slug}")
        st.download_button(
            "Descargar documento (.txt)",
            data=editado.encode("utf-8"),
            file_name=f"{sel_doc[:40].replace(' ', '_')}.txt",
            mime="text/plain",
        )
