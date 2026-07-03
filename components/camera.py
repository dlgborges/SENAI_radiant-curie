import streamlit as st
from controllers.app_controller import AppController
from PIL import Image
import io

def render_camera_tab(controller: AppController):
    st.markdown("### 📸 Captura de Imagem e Áudio em Tempo Real")
    st.markdown("Use a câmera abaixo para tirar uma foto e, opcionalmente, grave uma mensagem de voz sobre ela.")

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("#### 🎬 Entrada de Mídia")
        # 1. Microphone Audio input (Optional audio observation)
        audio_file = st.audio_input("🎙️ Grave um áudio de observação da imagem (opcional)")
        
        # 2. Camera Input (built-in live preview & shutter button)
        camera_image = st.camera_input("📷 Câmera (Clique no botão abaixo para capturar)")

    with col2:
        st.markdown("#### 🔍 Resultados da Análise")
        
        if camera_image:
            # Read image bytes
            image_bytes = camera_image.getvalue()
            
            # Read audio bytes if recorded
            audio_bytes = None
            audio_type = "audio/wav"
            if audio_file:
                audio_bytes = audio_file.getvalue()
                audio_type = audio_file.type

            # Check if this image has already been analyzed to avoid re-running on every render
            image_id = hash(image_bytes)
            
            # Initialize session state for tracking current analysis
            if "last_processed_image_id" not in st.session_state or st.session_state.last_processed_image_id != image_id:
                with st.spinner("⚡ Processando imagem por visão computacional e transcrevendo áudio..."):
                    result = controller.process_new_capture(
                        image_bytes=image_bytes,
                        audio_bytes=audio_bytes,
                        audio_content_type=audio_type
                    )
                    if result:
                        st.session_state.current_analysis = result
                        st.session_state.last_processed_image_id = image_id
                        st.success("✅ Captura e análise persistidas com sucesso!")
                        # Trigger history refresh
                        st.session_state.needs_refresh = True
                    else:
                        st.error("❌ Ocorreu um erro ao processar ou salvar a captura.")
                        st.session_state.current_analysis = None
            
            # Render results from session state
            if "current_analysis" in st.session_state and st.session_state.current_analysis:
                res = st.session_state.current_analysis
                
                # Show main description card
                st.markdown(
                    f"""
                    <div class="result-card">
                        <h4 style="margin-top:0; color:#9D4EDD;">📝 Descrição da Imagem</h4>
                        <p style="font-size:1.1rem; line-height:1.6; margin-bottom:0;">{res['descricao']}</p>
                    </div>
                    """, 
                    unsafe_allow_html=True
                )

                # Show Audio Transcription
                if res['transcricao']:
                    st.markdown("##### 🗣️ Transcrição do Áudio de Observação")
                    st.info(res['transcricao'])
                else:
                    st.markdown("##### 🗣️ Transcrição do Áudio de Observação")
                    st.caption("Nenhum áudio foi fornecido para esta captura.")

                # Layout metadata metrics
                m_col1, m_col2 = st.columns(2)
                with m_col1:
                    st.markdown(
                        f"""
                        <div class="metric-card">
                            <div class="metric-title">💡 Luminosidade</div>
                            <div class="metric-value">{res['luminosidade']}</div>
                            <span style="font-size:0.85rem; color:#8C8C9A;">{res['json_resultado']['luminosidade']['description']}</span>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    st.markdown(
                        f"""
                        <div class="metric-card">
                            <div class="metric-title">👥 Quantidade de Pessoas</div>
                            <div class="metric-value">{res['quantidade_pessoas']}</div>
                            <span style="font-size:0.85rem; color:#8C8C9A;">Detectadas por IA</span>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                with m_col2:
                    st.markdown(
                        f"""
                        <div class="metric-card">
                            <div class="metric-title">📐 Nitidez (Laplacian Var)</div>
                            <div class="metric-value">{res['nitidez']}</div>
                            <span style="font-size:0.85rem; color:#8C8C9A;">{res['json_resultado']['sharpness']['description']}</span>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    st.markdown(
                        f"""
                        <div class="metric-card">
                            <div class="metric-title">👤 Rostos Encontrados</div>
                            <div class="metric-value">{res['rostos']}</div>
                            <span style="font-size:0.85rem; color:#8C8C9A;">Cascatas de Haar</span>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                # Detailed metadata details
                st.markdown("##### 📊 Detalhes Demográficos & IA")
                st.write(f"**Idade Aproximada:** {res['idade']}")
                st.write(f"**Emoção Predominante:** {res['emocao']}")
                st.write(f"**Resolução:** {res['json_resultado']['resolution']}")
                st.write(f"**Horário:** {res['json_resultado']['time']} | **Data:** {res['json_resultado']['date']}")

                # Dominant Colors Section
                st.markdown("##### 🎨 Cores Predominantes")
                colors_html = "".join([
                    f'<div class="color-swatch" style="background-color: {color};" title="{color}"></div>' 
                    for color in res['cores']
                ])
                st.markdown(
                    f"""
                    <div class="color-swatch-container">
                        {colors_html}
                    </div>
                    """, 
                    unsafe_allow_html=True
                )
                
                # Show saved image path details
                st.caption(f"Salvo localmente em: `{res['image_path']}`")
        else:
            st.info("💡 Tire uma foto com a câmera no painel lateral esquerdo para visualizar os resultados da análise.")
            st.session_state.current_analysis = None
