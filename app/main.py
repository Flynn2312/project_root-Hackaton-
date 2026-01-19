import sys
import os
import streamlit as st
import pandas as pd
from datetime import datetime
import plotly.express as px

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.processor import process

# конфигурация стрниц
st.set_page_config(layout="wide", page_title="Анализ риска госзакупок")
st.title("📊 Анализ риска госзакупок (МОК ДАННЫЕ)")

# инициализация session_state дляхранения данных и времеи анализа
if 'df_analysis' not in st.session_state:
    st.session_state.df_analysis = pd.DataFrame()
if 'last_analysis_time' not in st.session_state:
    st.session_state.last_analysis_time = None

if st.button("Запустить анализ"):
    with st.spinner("Выполняется анализ данных..."):
        df = process()
        st.session_state.df_analysis = df
        st.session_state.last_analysis_time = datetime.now()
    st.success("Анализ завершён!")

#отображение времени последнего анализа
if st.session_state.last_analysis_time:
    st.info(f"Последний анализ: {st.session_state.last_analysis_time.strftime('%d.%m.%Y %H:%M:%S')}")


#весь код, который работает с df_display, должен быть здесь
if not st.session_state.df_analysis.empty:
    df_display = st.session_state.df_analysis.copy()

    #sidebar для фильтров
    with st.sidebar:
        st.header("⚙️ Фильтры")

        search_query = st.text_input("Поиск по наименованию, поставщику или заказчику", "")
        if search_query:
            df_display = df_display[
                df_display["item"].str.contains(search_query, case=False, na=False) |
                df_display["supplier"].str.contains(search_query, case=False, na=False) |
                df_display["customer"].str.contains(search_query, case=False, na=False)
            ]

        all_risk_levels = ["green", "yellow", "orange", "red"]
        selected_risk_levels = st.multiselect(
            "Фильтр по уровню риска",
            options=all_risk_levels,
            default=all_risk_levels
        )
        if selected_risk_levels:
            df_display = df_display[df_display["risk_level"].isin(selected_risk_levels)]
        else:
            
            df_display = pd.DataFrame()

   
        #  блок должен выполняться только если df_display не пуст и имеет столбец price
        if not df_display.empty and 'price' in df_display.columns:
            min_price_data, max_price_data = int(df_display['price'].min()), int(df_display['price'].max())
            if min_price_data == max_price_data: #обработка случая, когда все цены одинаковы
                price_range = st.slider(
                    "Фильтр по цене (KZT)",
                    min_value=min_price_data,
                    max_value=max_price_data + 1, 
                    value=(min_price_data, max_price_data + 1)
                )
            else:
                price_range = st.slider(
                    "Фильтр по цене (KZT)",
                    min_value=min_price_data,
                    max_value=max_price_data,
                    value=(min_price_data, max_price_data)
                )
            df_display = df_display[(df_display['price'] >= price_range[0]) & (df_display['price'] <= price_range[1])]


    #метрики-карточки
    st.subheader("Обзор Анализа")
    if not df_display.empty:
        if 'risk_level' in df_display.columns:
            total_items = len(df_display)
            red_risks = (df_display['risk_level'] == 'red').sum()
            orange_risks = (df_display['risk_level'] == 'orange').sum()
            yellow_risks = (df_display['risk_level'] == 'yellow').sum()
            green_risks = (df_display['risk_level'] == 'green').sum()

            col_metric1, col_metric2, col_metric3, col_metric4, col_metric5 = st.columns(5)
            with col_metric1:
                st.metric(label="Всего записей", value=total_items)
            with col_metric2:
                st.metric(label="Красные риски", value=red_risks, delta=f"{round(red_risks/total_items*100, 1) if total_items > 0 else 0}%", delta_color="inverse")
            with col_metric3:
                st.metric(label="Оранжевые риски", value=orange_risks, delta=f"{round(orange_risks/total_items*100, 1) if total_items > 0 else 0}%", delta_color="inverse")
            with col_metric4:
                st.metric(label="Желтые риски", value=yellow_risks, delta=f"{round(yellow_risks/total_items*100, 1) if total_items > 0 else 0}%")
            with col_metric5:
                st.metric(label="Зеленые риски", value=green_risks, delta=f"{round(green_risks/total_items*100, 1) if total_items > 0 else 0}%")
        else:
            st.info("Столбец 'risk_level' отсутствует в данных для отображения метрик.")
    else:
        st.info("Нет данных для отображения метрик после применения фильтров.")

    #улучшенная обраотка red риска
    st.subheader("Критические риски")
    if not df_display.empty and 'risk_level' in df_display.columns:
        red_risk_df = df_display[df_display['risk_level'] == 'red']
        if not red_risk_df.empty:
            st.error("🚨 **ВНИМАНИЕ: Обнаружены критические (КРАСНЫЕ) риски!**")
            st.write("Следующие закупки имеют наивысший уровень риска:")
            #функция для условного форматирования таблицы
            def color_risk_level(val):
                if val == 'red': return 'background-color: #ffcccc; font-weight: bold;'
                elif val == 'orange': return 'background-color: #fff0d9;'
                elif val == 'yellow': return 'background-color: #ffffcc;'
                elif val == 'green': return 'background-color: #e0ffe0;'
                return ''
            st.dataframe(red_risk_df[["item", "price", "supplier", "customer", "risk_level"]].style.applymap(color_risk_level, subset=['risk_level']).format({"price": "₸{:,.0f}"}),
                                use_container_width=True)
            st.markdown("---")
        else:
            st.success("🎉 Отлично! Критические (красные) риски не обнаружены среди отфильтрованных данных.")
    else:
        st.info("Нет данных или отсутствует столбец 'risk_level' для отображения красных рисков.")


    st.subheader("📝 Результаты анализа")
    #функция для условного форматирования таблицы 
    def color_risk_level(val):
        if val == 'red': return 'background-color: #ffe0e0; font-weight: bold;' 
        elif val == 'orange': return 'background-color: #fff0d9;'
        elif val == 'yellow': return 'background-color: #ffffcc;'
        elif val == 'green': return 'background-color: #e0ffe0;'
        return ''

    #применение стилей и форматированиек цены
    if not df_display.empty and all(col in df_display.columns for col in ["item", "price", "supplier", "customer", "risk_level"]):
        styled_df = df_display[["item", "price", "supplier", "customer", "risk_level"]].style \
            .format({"price": "₸{:,.0f}"}) \
            .applymap(color_risk_level, subset=['risk_level'])

        st.dataframe(styled_df, use_container_width=True)
    else:
        st.info("Нет данных или отсутствуют необходимые столбцы для отображения результатов анализа.")

    #распределение рисков 
    st.subheader("📊 Распределение рисков")
    if not df_display.empty and 'risk_level' in df_display.columns: # Проверяем, что df_display не пуст и имеет 'risk_level'
        risk_counts = df_display["risk_level"].value_counts().reindex(["green", "yellow", "orange", "red"], fill_value=0)

        #цветная карта дял графика
        color_map = {"green": "#4CAF50", "yellow": "#FFEB3B", "orange": "#FF9800", "red": "#F44336"}

        risk_df_for_chart = risk_counts.reset_index()
        risk_df_for_chart.columns = ['Risk Level', 'Count']
        fig = px.bar(risk_df_for_chart, x='Risk Level', y='Count',
                     color='Risk Level',
                     color_discrete_map=color_map,
                     title="Распределение рисков по уровням")
        fig.update_layout(xaxis_title="Уровень риска", yaxis_title="Количество")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Нет данных или отсутствует столбец 'risk_level' для построения графика распределения рисков.")

    #распределение цен по ур риска
    st.subheader("💰 Распределение цен по уровням риска")
    if not df_display.empty and 'risk_level' in df_display.columns and 'price' in df_display.columns:
        fig_box = px.box(df_display, x="risk_level", y="price",
                         category_orders={"risk_level": ["green", "yellow", "orange", "red"]},
                         color="risk_level",
                         color_discrete_map=color_map, 
                         title="Распределение цен по уровням риска")
        fig_box.update_layout(xaxis_title="Уровень риска", yaxis_title="Цена (KZT)")
        st.plotly_chart(fig_box, use_container_width=True)
    else:
        st.info("Данные отсутствуют или не хватает столбцов ('risk_level', 'price') для построения распределения цен.")

   
    st.subheader("🏆 Топ-5 Поставщиков и Заказчиков по риску")

    if not df_display.empty and 'risk_level' in df_display.columns and 'supplier' in df_display.columns and 'customer' in df_display.columns:
        col_top1, col_top2 = st.columns(2)
        with col_top1:
            # Топ-5 Поставщиков по красным или оранжевым рискам
            risky_suppliers = df_display[df_display['risk_level'].isin(['red', 'orange'])]
            top_suppliers = risky_suppliers['supplier'].value_counts().head(5).reset_index()
            top_suppliers.columns = ['Поставщик', 'Количество рисковых закупок']
            if not top_suppliers.empty:
                st.write("Наиболее рискованные поставщики:")
                st.dataframe(top_suppliers, use_container_width=True)
            else:
                st.info("Нет рискованных поставщиков для отображения.")

        with col_top2:
            # тоже Топ-5 Заказчиков по красным или оранжевым рискам
            risky_customers = df_display[df_display['risk_level'].isin(['red', 'orange'])]
            top_customers = risky_customers['customer'].value_counts().head(5).reset_index()
            top_customers.columns = ['Заказчик', 'Количество рисковых закупок']
            if not top_customers.empty:
                st.write("Наиболее рискованные заказчики:")
                st.dataframe(top_customers, use_container_width=True)
            else:
                st.info("Нет рискованных заказчиков для отображения.")
    else:
        st.info("Данные отсутствуют или не хватает необходимых столбцов для анализа рискованных поставщиков/заказчиков.")


else: #этот else относится к самому первому if not st.session_state.df_analysis.empty: (на всякий случай написал, чтобы не забыть)
    st.info("Нажмите 'Запустить анализ', чтобы получить данные.")