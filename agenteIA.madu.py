import os
import streamlit as st
from crewai import Agent, Task, Crew, Process, LLM

# --- INTERFACE ---
st.header("Gerador de Histórias")
st.write("Informe as preferências da obra:")

tema = st.text_input('Resumo do conto', placeholder='Ex: Princesa envenenada por uma bruxa')
nivel = st.text_input('Público alvo', placeholder='Ex: crianças, adultos, adolescentes...')
personagens = st.number_input('Quantidade de personagens', min_value=1, max_value=10, value=4)
tam = st.text_input('Tamanho da história', placeholder='Ex: curta, longa, extensa...')

mostrar_conto = st.toggle("Gerar e mostrar história", value=True)
executar = st.button("Gerar história")


api_key = 'apikey'

# --- EXECUÇÃO ---
if executar:
    if not api_key or not tema:
        st.error("Por favor, informe a API key e o tema do conto.")
        st.stop()

    # Modelo de linguagem
    llm = LLM(
        model="groq/llama-3.3-70b-versatile",
        api_key=api_key,
        temperature= 1.0
    )

    # Agente escritor
    agente_conto = Agent(
        role="Criador de histórias",
        goal=(
            f"Escrever uma HISTÓRIA {tam}, criativa e autoral. "
            f"Ela deve ter início, meio e fim, sobre {tema}, voltada para o público {nivel}. "
            f"A história deve possuir {personagens} personagens bem desenvolvidos e entregados durante o enredo da história, com uma linguagem dinâmica, "
            f"com contexto criativo e história criativa, sem previsibilidade."
        ),
        backstory="Você é um autor habilidoso em criar histórias diferentes, criativas e originais.",
        llm=llm,
        verbose=False
    )

    # Tarefa de criação
    t_conto = Task(
        description=(
            f"Escreva em português uma história criativa sobre **{tema}** com **{personagens} personagens**, "
            f"para o público **{nivel}**, e de tamanho **{tam}**. "
            "Inclua início, meio e fim, e formate o texto em Markdown com título e parágrafos curtos."
        ),
        agent=agente_conto,
        expected_output=f"História em Markdown com título, parágrafos {tam} ."
    )

    # Equipe e processo
    crew = Crew(
        agents=[agente_conto],
        tasks=[t_conto],
        process=Process.sequential,
    )

    # Execução do processo
    resultado = crew.kickoff(inputs={
        "tema": tema,
        "nivel": nivel or "não informado",
        "personagens": personagens or "não informado",
        "tam": tam or "não informado"
    })

    # Obtém saída do conto
    conto_out = getattr(t_conto, "output", None) or getattr(t_conto, "result", "") or resultado or ""

    # Exibição do resultado
    if mostrar_conto:
        aba_conto, = st.tabs(["Conto"])
        with aba_conto:
            st.markdown(conto_out)
    else:
        st.success("História gerada com sucesso! (Exibição desativada)")

