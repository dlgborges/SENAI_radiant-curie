import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, date
from controllers.app_controller import AppController
from utils.logger import logger

def render_history_tab(controller: AppController):
    st.markdown("### 🗄️ Histórico de Análises")

    # 1. Filters & Search Box
    col_s, col_d1, col_d2 = st.columns([2, 1, 1])
    with col_s:
        search_query = st.text_input("🔍 Buscar no histórico (palavra-chave)", placeholder="Ex: Rosto, Pessoa, Escuro...")
    with col_d1:
        start_date = st.date_input("De (Data inicial)", value=None)
    with col_d2:
        end_date = st.date_input("Até (Data final)", value=None)

    # Trigger refresh logic
    if "needs_refresh" not in st.session_state:
        st.session_state.needs_refresh = False

    # Get data from database
    history_data = controller.get_history(
        search_query=search_query if search_query.strip() != "" else None,
        start_date=start_date,
        end_date=end_date
    )

    # 2. Export Actions
    if history_data:
        exp_col1, exp_col2, _ = st.columns([1, 1, 2])
        with exp_col1:
            # Export CSV
            df = pd.DataFrame(history_data)
            # Remove raw json_resultado for simpler CSV
            if "json_resultado" in df.columns:
                df_csv = df.drop(columns=["json_resultado"])
            else:
                df_csv = df
            csv_bytes = df_csv.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Exportar para CSV",
                data=csv_bytes,
                file_name=f"historico_analises_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        with exp_col2:
            # Export JSON
            json_bytes = json.dumps(history_data, indent=2, ensure_ascii=False).encode('utf-8')
            st.download_button(
                label="📥 Exportar para JSON",
                data=json_bytes,
                file_name=f"historico_analises_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )

    st.markdown("---")

    # 3. List entries
    if not history_data:
        st.info("Nenhum registro encontrado correspondente aos filtros.")
        return

    # Check if a visualizer item is selected
    if "selected_id" not in st.session_state:
        st.session_state.selected_id = None

    # Draw selected details if active
    if st.session_state.selected_id:
        selected_item = next((item for item in history_data if item["id"] == st.session_state.selected_id), None)
        if selected_item:
            st.markdown("#### 👁️ Visualizador Detalhado")
            det_col1, det_col2 = st.columns([1, 1.2])
            
            with det_col1:
                # Show image
                if os.path.exists(selected_item["image_path"]):
                    st.image(selected_item["image_path"], use_container_width=True)
                else:
                    st.warning("⚠️ Imagem não encontrada no servidor local.")
                
                # Download image button
                img_bytes = b""
                if os.path.exists(selected_item["image_path"]):
                    try:
                        with open(selected_item["image_path"], "rb") as f:
                            img_bytes = f.read()
                    except Exception as e:
                        logger.error(f"Error reading file for download: {e}")
                
                if img_bytes:
                    st.download_button(
                        label="💾 Baixar Fotografia",
                        data=img_bytes,
                        file_name=os.path.basename(selected_item["image_path"]),
                        mime="image/jpeg",
                        key=f"dl_det_{selected_item['id']}"
                    )
            
            with det_col2:
                st.subheader(f"Análise #{selected_item['id']}")
                st.caption(f"Capturado em: {selected_item['created_at'].replace('T', ' ')}")
                
                st.markdown(f"**Descrição:** {selected_item['descricao']}")
                st.markdown(f"**Objetos:** {', '.join(selected_item['objetos'])}")
                
                c1, c2 = st.columns(2)
                c1.metric("Pessoas", selected_item["quantidade_pessoas"])
                c1.metric("Rostos", selected_item["rostos"])
                c2.metric("Luminosidade", selected_item["luminosidade"])
                c2.metric("Nitidez", selected_item["nitidez"])

                st.write(f"**Idade aproximada:** {selected_item['idade']}")
                st.write(f"**Emoção predominante:** {selected_item['emocao']}")

                # Color swatches
                st.markdown("**Cores Predominantes:**")
                swatches = "".join([
                    f'<div class="color-swatch" style="background-color: {color};" title="{color}"></div>' 
                    for color in selected_item['cores']
                ])
                st.markdown(f'<div class="color-swatch-container">{swatches}</div>', unsafe_allow_html=True)

                st.markdown("---")
                if selected_item["transcricao"]:
                    st.markdown("**Transcrição do Áudio:**")
                    st.info(selected_item["transcricao"])
                    
                    if st.button("🔇 Excluir Transcrição", key=f"del_trans_{selected_item['id']}"):
                        if controller.delete_audio_from_analysis(selected_item["id"]):
                            st.success("Transcrição removida!")
                            st.rerun()
                else:
                    st.markdown("**Sem transcrição de áudio.**")
                    # Inserir audio section
                    new_audio = st.audio_input("🎙️ Adicionar áudio para transcrever", key=f"audio_add_{selected_item['id']}")
                    if new_audio:
                        if st.button("🎙️ Processar e Salvar Áudio", key=f"confirm_audio_{selected_item['id']}"):
                            with st.spinner("Processando áudio..."):
                                success = controller.add_audio_to_analysis(
                                    analysis_id=selected_item["id"],
                                    audio_bytes=new_audio.getvalue(),
                                    content_type=new_audio.type
                                )
                                if success:
                                    st.success("Áudio processado e transcrito!")
                                    st.rerun()
                                else:
                                    st.error("Falha ao salvar transcrição.")

                # Action close visualizer
                if st.button("❌ Fechar Visualizador", key="close_det"):
                    st.session_state.selected_id = None
                    st.rerun()

            st.markdown("---")

    # Render list
    for record in history_data:
        with st.container():
            # Standard grid layout for each record
            col_img, col_info, col_act = st.columns([1, 3, 1.2])
            
            with col_img:
                if os.path.exists(record["image_path"]):
                    st.image(record["image_path"], width=120)
                else:
                    st.caption("Sem imagem")
            
            with col_info:
                # Convert created_at string to pretty format
                try:
                    dt = datetime.fromisoformat(record["created_at"])
                    pretty_date = dt.strftime("%d/%m/%Y %H:%M:%S")
                except Exception:
                    pretty_date = record["created_at"]

                st.markdown(f"**Data:** `{pretty_date}` | **Pessoas:** `{record['quantidade_pessoas']}`")
                st.markdown(f"**Descrição:** {record['descricao']}")
                if record["objetos"]:
                    st.markdown(f"**Objetos:** {', '.join(record['objetos'])}")
                if record["transcricao"]:
                    st.markdown(f"🗣️ *'{record['transcricao']}'*")
            
            with col_act:
                # View details
                if st.button("👁️ Visualizar", key=f"view_{record['id']}", use_container_width=True):
                    st.session_state.selected_id = record["id"]
                    st.rerun()
                
                # Download button
                img_data = b""
                if os.path.exists(record["image_path"]):
                    try:
                        with open(record["image_path"], "rb") as f:
                            img_data = f.read()
                    except Exception:
                        pass
                
                if img_data:
                    st.download_button(
                        label="💾 Download",
                        data=img_data,
                        file_name=os.path.basename(record["image_path"]),
                        mime="image/jpeg",
                        key=f"dl_{record['id']}",
                        use_container_width=True
                    )
                
                # Delete button
                if st.button("🗑️ Excluir", key=f"del_{record['id']}", use_container_width=True):
                    if controller.delete_analysis(record["id"]):
                        st.success("Excluído com sucesso!")
                        if st.session_state.selected_id == record["id"]:
                            st.session_state.selected_id = None
                        st.rerun()
                    else:
                        st.error("Falha ao excluir.")
            
            st.markdown("<hr style='margin: 10px 0; border: 0; border-top: 1px solid rgba(255,255,255,0.05);'>", unsafe_allow_html=True)
