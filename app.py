import streamlit as st
from fpdf import FPDF
from datetime import datetime
import os

# --- FUNÇÃO DE FORMATAÇÃO PARA REAIS (PT-BR) ---
def formatar_real(valor):
    # Formata com vírgula nas milhares e ponto no decimal, depois inverte
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

# 1. Banco de Dados de Custos (Baseado na tabela Dr. Fiscal)
dados_custo = {
    "limite": [70000, 150000, 300000, 450000, 600000, 850000, 1000000, 3000000],
    12: [2500.00, 2917.80, 11671.20, 14589.00, 17506.80, 23342.40, 26260.20, 29178.00],
    24: [3890.40, 5835.60, 11671.20, 14589.00, 17506.80, 23342.40, 26260.20, 29178.00],
    36: [5835.60, 8753.40, 11671.20, 14589.00, 17506.80, 23342.40, 26260.20, 29178.00],
    48: [7780.80, 11671.20, 15561.60, 19452.00, 23342.40, 31123.20, 35013.60, 38904.00],
    60: [9726.00, 14589.00, 19452.00, 24315.00, 29178.00, 38904.00, 43767.00, 48630.00]
}

def buscar_custo_interno(valor, meses_ref):
    for i, limite in enumerate(dados_custo["limite"]):
        if valor <= limite:
            return dados_custo[meses_ref][i]
    return dados_custo[meses_ref][-1]

st.set_page_config(page_title="Gerador de Propostas RPC", layout="wide")

# Banner de imagem (opcional, se quiser colocar no topo do app também)
bg_image_path = 'tela_inicial.png'
if os.path.exists(bg_image_path):
    st.image(bg_image_path, use_container_width=True)

st.title("📄 Gerador de Propostas RPC - Dr. Fiscal")

# --- LAYOUT PRINCIPAL (Igual à sua imagem) ---
st.subheader("👤 Identificação")
col1, col2 = st.columns(2)
with col1:
    consultor = st.text_input("Consultor Responsável")
with col2:
    unidade = st.text_input("Unidade")

st.subheader("🏢 Dados do Cliente")
col3, col4 = st.columns(2)
with col3:
    razao_social = st.text_input("Razão Social")
with col4:
    cnpj = st.text_input("CNPJ")

st.subheader("💰 Parâmetros do Serviço")
col5, col6 = st.columns(2)
with col5:
    valor_credito = st.number_input("Faixa de Crédito (R$)", min_value=0.0, step=1000.0, format="%.2f")
with col6:
    meses = st.selectbox("Quantidade de Meses do Diagnóstico", [12, 24, 36, 48, 60])

percentual = st.slider("Percentual da Unidade (%)", 0, 99, 25) / 100

col7, col8, col9 = st.columns(3)
with col7:
    parcelas = st.number_input("Quantidade de Parcelas", 1, 12, 5)
with col8:
    vencimento = st.text_input("Data do 1º Vencimento", value=datetime.today().strftime('%d/%m/%Y'))
with col9:
    horas_tecnicas = st.number_input("Horas Técnicas (Informativo)", value=20)


# --- BARRA LATERAL (BOTÃO DE GERAÇÃO) ---
with st.sidebar:
    st.write("") # Espaço em branco
    st.write("")
    gerar_btn = st.button("Gerar Proposta Profissional", use_container_width=True, type="primary")

if gerar_btn:
    if not razao_social or not consultor:
        st.error("Por favor, preencha a Razão Social e o Consultor.")
    elif not os.path.exists(bg_image_path):
        st.error(f"Erro: A imagem '{bg_image_path}' não foi encontrada para o cabeçalho do PDF.")
    else:
        custo_base = buscar_custo_interno(valor_credito, meses)
        total_servico = custo_base / (1 - percentual)
        valor_parcela = total_servico / parcelas

        # --- GERAÇÃO DO PDF ---
        pdf = FPDF()
        pdf.add_page()
        
        # Imagem de fundo no cabeçalho
        pdf.image(bg_image_path, 0, 0, w=210, h=45) 

        # Estilo Texto Cabeçalho
        pdf.set_text_color(255, 255, 255) 
        pdf.set_font("Arial", 'B', 16)
        pdf.set_y(15)
        pdf.cell(0, 10, "PROPOSTA DE PRESTACAO DE SERVICOS - RPC", ln=True, align='C')
        
        pdf.set_font("Arial", size=10)
        pdf.cell(0, 10, f"Unidade: {unidade} | Consultor: {consultor}", ln=True, align='C')
        
        # Reset para texto preto e desce a página
        pdf.set_text_color(0, 0, 0)
        pdf.set_y(50) 
        
        # Tabela de Identificação
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(40, 8, "EMPRESA:", 1)
        pdf.set_font("Arial", size=11)
        pdf.cell(0, 8, razao_social, 1, ln=True)
        
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(40, 8, "SERVICO:", 1)
        pdf.set_font("Arial", size=11)
        pdf.cell(0, 8, "Retificacoes Das Declaracoes e Compensacoes Mensais", 1, ln=True)
        
        # Conteúdo Técnico
        pdf.ln(10)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, "1. OBJETIVO E ESCOPO", ln=True)
        pdf.set_font("Arial", size=11)
        texto_escopo = (
            "O servico de Retificacoes e Procedimentos de Compensacao preve a retificacao "
            "de todas as obrigacoes fiscais acessorias necessarias para a correta habilitacao "
            "dos ativos e dos passivos identificados no trabalho de Diagnostico Tributario. "
            "Estao contempladas a retificacao de DCTF, ECF e EFD Contribuicoes."
        )
        pdf.multi_cell(0, 7, texto_escopo)
        
        # Investimento (AGORA FORMATADO EM REAIS)
        pdf.ln(10)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, "2. INVESTIMENTO E CONDICOES", ln=True)
        pdf.set_font("Arial", size=11)
        
        # Usando a função formatar_real() aqui:
        pdf.cell(0, 8, f"Remuneracao Total: R$ {formatar_real(total_servico)}", ln=True)
        pdf.cell(0, 8, f"Forma de Pagamento: {parcelas} parcelas de R$ {formatar_real(valor_parcela)}", ln=True)
        pdf.cell(0, 8, f"Primeiro Vencimento: {vencimento}", ln=True)
        pdf.cell(0, 8, f"Horas Tecnicas Alocadas: {horas_tecnicas} horas", ln=True)
        pdf.cell(0, 8, f"Prazo para Finalizacao: 60 dias", ln=True) 

        pdf.ln(10)
        pdf.set_font("Arial", 'I', 10)
        pdf.cell(0, 10, "Esta proposta tem validade de 3 dias uteis.", ln=True)

        try:
            pdf_output = bytes(pdf.output())
        except TypeError:
            pdf_output = pdf.output(dest='S').encode('latin-1')

        st.success("Cálculo realizado com sucesso!")
        st.download_button(
            label="📥 Baixar Proposta em PDF",
            data=pdf_output,
            file_name=f"Proposta_RPC_{razao_social}.pdf",
            mime="application/pdf",
            type="primary"
        )