from datetime import datetime
import hashlib
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="Contratación Pública", layout="wide")

BASE_DIR = Path(__file__).parent
NORMATIVA_VIGENTE = BASE_DIR / "data" / "normativa" / "vigente"
NORMATIVA_HIST = BASE_DIR / "data" / "normativa" / "historico"
PLANTILLAS_DIR = BASE_DIR / "data" / "plantillas"
EXPEDIENTES_DIR = BASE_DIR / "data" / "expedientes"

for d in (NORMATIVA_VIGENTE, NORMATIVA_HIST, PLANTILLAS_DIR, EXPEDIENTES_DIR):
    d.mkdir(parents=True, exist_ok=True)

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

st.session_state.setdefault("cp_entidad", "")
st.session_state.setdefault("cp_docs_generados", {})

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
            "1. Proyecto y Actores",
            "2. Módulos Art. 17 RGLOSNCP",
        ],
        key="cp_vista",
    )

normas_activas = [p for p in sorted(NORMATIVA_VIGENTE.glob("*")) if p.name != ".gitkeep"]

if vista == "0. Repositorio Legal Vigente":
    st.header("Repositorio Legal Vigente (Previo obligatorio)")
    st.caption("Carga o reemplaza normativa vigente; al subir un archivo con el mismo nombre, la versión anterior se archiva en histórico.")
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

elif vista == "1. Proyecto y Actores":
    if not normas_activas:
        st.warning("Recomendación: carga primero la normativa vigente en '0. Repositorio Legal Vigente'.")
    st.header("Ficha del Proyecto y Actores")
    st.text_area("Objeto de contratación", key="cp_objeto", height=90)

    c1, c2, c3 = st.columns(3)
    with c1:
        tipo_compra = st.selectbox("Tipo de compra", ["Bien", "Servicio", "Obra", "Consultoría"], key="cp_tipo_compra")
    with c2:
        st.selectbox("Ámbito", ["Planta Central", "Regional / Desconcentrada"], key="cp_ambito")
    with c3:
        st.text_input("CPC / Presupuesto referencial", key="cp_cpc_monto")

    if tipo_compra == "Bien":
        st.checkbox("Adquisición bajo Vigencia Tecnológica", key="cp_vigencia_tec")
        if st.session_state.get("cp_vigencia_tec"):
            st.text_input("Justificación de vigencia tecnológica (garantía, soporte, obsolescencia)", key="cp_vigencia_detalle")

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
    proceso = st.selectbox("Selecciona el proceso de contratación", list(PROCESOS_RGLOSNCP.keys()), key="cp_proceso_sel")
    slug = hashlib.md5(proceso.encode()).hexdigest()[:8]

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

    sel_proceso, sel_doc = st.session_state["cp_doc_sel"].split("::", 1) if "::" in st.session_state["cp_doc_sel"] else (proceso, botones[0])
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
        normas_ref = ", ".join(p.name for p in normas_activas) if normas_activas else "Normativa vigente cargada por el usuario"
        borrador = f"""MEMORANDO / DOCUMENTO: {sel_doc.upper()}
ENTIDAD CONTRATANTE: {st.session_state.get("cp_entidad") or "[Entidad Contratante]"}
PROCESO (ART. 17 RGLOSNCP): {proceso}
TIPO DE COMPRA: {st.session_state.get("cp_tipo_compra", "Bien")} | VIGENCIA TECNOLÓGICA: {vig_txt}
OBJETO DE CONTRATACIÓN: {objeto_doc or "[Ingresar objeto de contratación]"}
CRITERIO MEJOR VALOR POR DINERO: {criterio_final}
NORMATIVA VIGENTE DE REFERENCIA: {normas_ref}
MODELO INSTITUCIONAL: {modelo_inst.name if modelo_inst else "Redacción base conforme normativa vigente"}
DOCUMENTO GUÍA PREVIO: {guia_previa.name if guia_previa else "No adjunto"}

1. ANTECEDENTES Y MOTIVACIÓN LEGAL
En aplicación de la normativa vigente cargada en el Repositorio Legal Vigente y de los lineamientos internos del proceso ({sel_proceso}), se emite el presente documento para dar continuidad a la etapa correspondiente del expediente.

2. DESARROLLO TÉCNICO / ADMINISTRATIVO
- Objeto: {objeto_doc or "[Objeto por definir]"}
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
        editado = st.text_area("Borrador editable", value=texto_doc, height=340, key=f"area_{slug}")
        st.download_button(
            "Descargar documento (.txt)",
            data=editado.encode("utf-8"),
            file_name=f"{sel_doc[:40].replace(' ', '_')}.txt",
            mime="text/plain",
        )
