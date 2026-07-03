import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
from controllers.app_controller import AppController

def render_dashboard_tab(controller: AppController):
    st.markdown("### 📊 Dashboard de Métricas")

    # Fetch all data to perform analysis
    data = controller.get_history()

    if not data:
        st.info("💡 Realize algumas capturas de tela para visualizar gráficos e métricas no dashboard.")
        return

    # Convert to DataFrame
    df = pd.DataFrame(data)
    
    # 1. Metric Cards Row
    total_analyses = len(df)
    total_people = int(df["quantidade_pessoas"].sum())
    total_faces = int(df["rostos"].sum())
    avg_luminosity = float(df["luminosidade"].mean())
    avg_sharpness = float(df["nitidez"].mean())

    st.markdown("#### 📈 Indicadores Chave (KPIs)")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">📊 Total de Análises</div>
                <div class="metric-value">{total_analyses}</div>
                <span style="font-size:0.85rem; color:#8C8C9A;">Registros persistidos</span>
            </div>
            """,
            unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">👥 Pessoas Registradas</div>
                <div class="metric-value">{total_people}</div>
                <span style="font-size:0.85rem; color:#8C8C9A;">Total detectado</span>
            </div>
            """,
            unsafe_allow_html=True
        )
    with col3:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">💡 Luminosidade Média</div>
                <div class="metric-value">{avg_luminosity:.1f}</div>
                <span style="font-size:0.85rem; color:#8C8C9A;">Escala 0 a 255</span>
            </div>
            """,
            unsafe_allow_html=True
        )
    with col4:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">📐 Nitidez Média</div>
                <div class="metric-value">{avg_sharpness:.1f}</div>
                <span style="font-size:0.85rem; color:#8C8C9A;">Variância de Laplacian</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("---")
    st.markdown("#### 📊 Gráficos de Tendência e Distribuição")

    # 2. Charts Row 1: Captures over time & Object distributions
    char_col1, char_col2 = st.columns(2)

    with char_col1:
        st.markdown("##### 📅 Volume de Capturas por Data")
        # Extract dates from created_at
        df['date_only'] = df['created_at'].apply(lambda x: x.split("T")[0])
        captures_by_date = df.groupby('date_only').size().reset_index(name='count')
        
        # Plotly Line Chart
        fig_line = px.line(
            captures_by_date, 
            x='date_only', 
            y='count',
            labels={'date_only': 'Data', 'count': 'Quantidade'},
            markers=True,
            template="plotly_dark"
        )
        fig_line.update_traces(line_color='#9D4EDD', line_width=3, marker=dict(size=8, color='#00FF9D'))
        fig_line.update_layout(
            margin=dict(l=20, r=20, t=10, b=20),
            height=300,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_line, use_container_width=True)

    with char_col2:
        st.markdown("##### 🏷️ Frequência de Objetos Detectados")
        # Flatten all lists of objects
        all_objects = []
        for obj_list in df['objetos']:
            all_objects.extend(obj_list)
            
        object_counts = Counter(all_objects)
        df_objects = pd.DataFrame(object_counts.items(), columns=['objeto', 'quantidade']).sort_values(by='quantidade', ascending=False)
        
        if not df_objects.empty:
            # Plotly Bar Chart
            fig_bar = px.bar(
                df_objects.head(10),
                x='quantidade',
                y='objeto',
                orientation='h',
                labels={'quantidade': 'Frequência', 'objeto': 'Objeto'},
                template="plotly_dark"
            )
            fig_bar.update_traces(marker_color='#007BFF', marker_line_color='#00FF9D', marker_line_width=1)
            fig_bar.update_layout(
                margin=dict(l=20, r=20, t=10, b=20),
                height=300,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                yaxis={'categoryorder':'total ascending'}
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.caption("Nenhum objeto detectado para listagem.")

    # 3. Row 2: Luminosity vs Sharpness Scatter Plot
    st.markdown("##### 🌌 Distribuição Qualitativa: Luminosidade vs Nitidez")
    
    # Scatter plot
    fig_scatter = px.scatter(
        df,
        x='luminosidade',
        y='nitidez',
        color='quantidade_pessoas',
        size='rostos',
        hover_data=['id', 'descricao'],
        labels={
            'luminosidade': 'Luminosidade (Brilho Médio)', 
            'nitidez': 'Nitidez (Variância Laplacian)',
            'quantidade_pessoas': 'Pessoas'
        },
        template="plotly_dark",
        color_continuous_scale=px.colors.sequential.Viridis
    )
    fig_scatter.update_layout(
        margin=dict(l=20, r=20, t=10, b=20),
        height=350,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    st.plotly_chart(fig_scatter, use_container_width=True)
