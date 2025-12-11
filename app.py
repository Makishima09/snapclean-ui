# app.py - Transparent Background Remover con Streamlit
import streamlit as st
from transparent_background import Remover
from PIL import Image
import io
import time
import torch

# ============= CONFIGURACIÓN DE PÁGINA =============
st.set_page_config(
    page_title="AI Background Remover",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/plemeri/transparent-background',
        'Report a bug': "https://github.com/plemeri/transparent-background/issues",
        'About': """
        # AI Background Remover 🎨
        **Versión**: 1.0.0
        
        Eliminación automática de fondos usando **InSPyReNet**.
        
        Basado en el paper: *"Revisiting Image Pyramid Structure for High Resolution Salient Object Detection"* (ACCV 2022)
        """
    }
)

# ============= CSS PERSONALIZADO =============
st.markdown("""
<style>
    /* Ocultar elementos default */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Botón principal */
    .stButton>button {
        width: 100%;
        border-radius: 12px;
        height: 3.5em;
        font-weight: 600;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        color: white;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .stButton>button:hover {
        transform: translateY(-3px);
        box-shadow: 0 7px 20px rgba(102, 126, 234, 0.6);
    }
    
    /* Imágenes con efecto */
    .stImage {
        border-radius: 15px;
        box-shadow: 0 8px 16px rgba(0,0,0,0.15);
        transition: transform 0.3s ease;
    }
    
    .stImage:hover {
        transform: scale(1.02);
    }
    
    /* Progress bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Métricas */
    [data-testid="stMetricValue"] {
        font-size: 2.2em;
        font-weight: 700;
        color: #667eea;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        border: 2px dashed #667eea;
        border-radius: 12px;
        padding: 20px;
        background: rgba(102, 126, 234, 0.05);
    }
    
    /* Titulo principal */
    .main-title {
        font-size: 3.5em;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.2em;
    }
    
    .subtitle {
        text-align: center;
        font-size: 1.2em;
        color: #888;
        margin-bottom: 2em;
    }
</style>
""", unsafe_allow_html=True)

# ============= HEADER =============
st.markdown('<h1 class="main-title">🎨 AI Background Remover</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Elimina fondos automáticamente con Inteligencia Artificial</p>', unsafe_allow_html=True)

# ============= SIDEBAR =============
with st.sidebar:
    st.title("⚙️ Configuración")
    
    mode = st.selectbox(
        "🚀 Modo del Modelo",
        options=["fast", "base", "base-nightly"],
        index=0,
        help="**fast**: Rápido (384x384)\n\n**base**: Alta calidad (1024x1024)"
    )
    
    output_type = st.selectbox(
        "🎨 Tipo de Salida",
        options=["rgba", "green", "white", "blur", "overlay", "map"],
        format_func=lambda x: {
            "rgba": "🔳 Transparente (RGBA)",
            "green": "🟢 Pantalla Verde",
            "white": "⚪ Fondo Blanco",
            "blur": "💫 Difuminar Fondo",
            "overlay": "🎭 Overlay Verde",
            "map": "🗺️ Mapa de Saliencia"
        }[x]
    )
    
    st.divider()
    
    with st.expander("🔧 Opciones Avanzadas", expanded=False):
        use_threshold = st.toggle("Usar Threshold", value=False)
        threshold = st.slider("Threshold", 0.0, 1.0, 0.5, disabled=not use_threshold)
        reverse = st.toggle("Invertir (Remover Objeto)", value=False)
        resize_mode = st.radio("Resize", ["static", "dynamic"], horizontal=True)
        use_jit = st.toggle("TorchScript (JIT)", value=False)
    
    st.divider()
    st.info("💡 **Tip**: Usa modo 'fast' para pruebas rápidas")
    
    # Selección de dispositivo
    device_list = ["auto (detect)", "cpu"]
    if torch.cuda.is_available():
        device_list.append("cuda:0")

    device_choice = st.selectbox("🖥️ Dispositivo", device_list, index=0)

    # Información adicional
    with st.expander("ℹ️ Ayuda"):
        st.markdown("""
        ### 📖 Guía de Uso
        
        1. **Sube tu imagen** usando el botón de carga
        2. **Configura opciones** en este panel
        3. **Procesa** con el botón "Procesar Imagen"
        4. **Descarga** el resultado
        
        ### 🎨 Tipos de Salida
        
        - **rgba**: Fondo transparente (PNG)
        - **green**: Pantalla verde (chroma key)
        - **white**: Fondo blanco
        - **blur**: Difuminar el fondo
        - **overlay**: Overlay verde con bordes
        - **map**: Solo la máscara de saliencia
        
        ### ⚙️ Modos del Modelo
        
        - **fast**: Rápido (384x384) - ideal para pruebas
        - **base**: Alta calidad (1024x1024) - mejor para producción
        - **base-nightly**: Versión experimental
        """)

# ============= CACHÉ DEL MODELO =============
@st.cache_resource(show_spinner=False)
def load_remover(_mode, _resize, _jit, _device):
    """Carga el modelo una sola vez y lo mantiene en caché"""
    dev = None if _device.startswith("auto") else _device
    return Remover(mode=_mode, resize=_resize, jit=_jit, device=dev)

# ============= CONTENIDO PRINCIPAL =============
col1, col2 = st.columns(2, gap="large")

with col1:
    st.subheader("📤 Imagen Original")
    uploaded_file = st.file_uploader(
        "Arrastra tu imagen aquí o haz clic para seleccionar",
        type=['jpg', 'jpeg', 'png', 'bmp', 'webp'],
        label_visibility="collapsed"
    )
    
    if uploaded_file:
        image = Image.open(uploaded_file).convert('RGB')
        st.image(image, use_container_width=True, caption="Imagen Original")
        
        file_size = uploaded_file.size / 1024
        st.caption(f"📊 Tamaño: {file_size:.1f} KB • Dimensiones: {image.size[0]}x{image.size[1]} px")

with col2:
    st.subheader("📥 Resultado")
    
    if uploaded_file:
        if st.button("🚀 PROCESAR IMAGEN", type="primary"):
            try:
                with st.status("🔄 Procesando...", expanded=True) as status:
                    st.write("📥 Cargando modelo...")
                    remover = load_remover(mode, resize_mode, use_jit, device_choice)
                    
                    st.write("⚙️ Analizando imagen...")
                    start_time = time.time()
                    
                    result = remover.process(
                        image,
                        type=output_type,
                        threshold=threshold if use_threshold else None,
                        reverse=reverse
                    )
                    
                    processing_time = time.time() - start_time
                    st.write("✨ Aplicando post-procesamiento...")
                    status.update(label="✅ ¡Completado!", state="complete")
                
                st.toast(f'✅ ¡Imagen procesada en {processing_time:.2f}s!', icon='✅')
                st.image(result, use_container_width=True, caption="Resultado Procesado")
                
                # Preparar descarga
                buf = io.BytesIO()
                if output_type == "rgba":
                    result.save(buf, format='PNG')
                    file_ext, mime = "png", "image/png"
                else:
                    result.save(buf, format='JPEG', quality=95)
                    file_ext, mime = "jpg", "image/jpeg"
                
                st.download_button(
                    label="⬇️ DESCARGAR RESULTADO",
                    data=buf.getvalue(),
                    file_name=f"output_{output_type}.{file_ext}",
                    mime=mime,
                    use_container_width=True
                )
                
                # Métricas de rendimiento
                st.divider()
                col_a, col_b, col_c, col_d = st.columns(4)
                col_a.metric("⏱️ Tiempo", f"{processing_time:.2f}s")
                col_b.metric("🎯 Modo", mode.upper())
                col_c.metric("🖥️ Dispositivo", device_choice.split()[0].upper())
                col_d.metric("📄 Formato", file_ext.upper())
                
            except Exception as e:
                st.error(f"❌ Error al procesar la imagen: {str(e)}")
                with st.expander("Ver detalles del error"):
                    st.exception(e)
    else:
        st.info("👈 Sube una imagen en la columna izquierda para comenzar")

# ============= EJEMPLOS Y DEMOS =============
st.divider()

with st.expander("🎬 Ver Ejemplos", expanded=False):
    st.markdown("### 📸 Ejemplos de Uso")
    
    example_cols = st.columns(3)
    
    with example_cols[0]:
        st.markdown("**🔳 Fondo Transparente**")
        st.markdown("Ideal para logos, productos, retratos")
        
    with example_cols[1]:
        st.markdown("**🟢 Pantalla Verde**")
        st.markdown("Para edición de video y chroma key")
        
    with example_cols[2]:
        st.markdown("**💫 Fondo Difuminado**")
        st.markdown("Efecto profesional tipo retrato")

# ============= FOOTER =============
st.divider()

footer_col1, footer_col2, footer_col3 = st.columns(3)

with footer_col1:
    st.markdown("**📚 Recursos**")
    st.markdown("[GitHub Repo](https://github.com/plemeri/transparent-background)")
    st.markdown("[Documentación](https://github.com/plemeri/transparent-background#readme)")

with footer_col2:
    st.markdown("**🧠 Tecnología**")
    st.markdown("InSPyReNet (ACCV 2022)")
    st.markdown("Swin Transformer + PyTorch")

with footer_col3:
    st.markdown("**⚡ Stack**")
    st.markdown("Python + Streamlit")
    st.markdown("Deep Learning + Computer Vision")

st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: #888;'>Hecho con ❤️ usando Streamlit y transparent-background</p>",
    unsafe_allow_html=True
)

