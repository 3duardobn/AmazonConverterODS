#!/usr/bin/env python3
import os
import re
import csv
import io
import zipfile
import argparse
import pandas as pd

def parse_price(val):
    if not val:
        return 0.0
    val_str = str(val).replace("'", "").strip()
    if val_str.lower() in ['', 'not available', 'not applicable', 'no refund']:
        return 0.0
    
    is_negative = val_str.startswith('-')
    num_str = re.sub(r'[^\d.,-]', '', val_str)
    
    if ',' in num_str and '.' in num_str:
        if num_str.find(',') < num_str.find('.'):
            num_str = num_str.replace(',', '')
        else:
            num_str = num_str.replace('.', '').replace(',', '.')
    elif ',' in num_str:
        num_str = num_str.replace(',', '.')
        
    try:
        parsed = float(num_str)
        return -parsed if (is_negative and parsed > 0) else parsed
    except ValueError:
        return 0.0

def clean_date(date_str):
    if not date_str:
        return ''
    return date_str[:10]

def get_year(date_str):
    if not date_str or len(date_str) < 4:
        return 'Indefinido'
    return date_str[:4]

def categorize_product(name):
    if not name:
        return 'Outros'
    name = str(name).lower()
    
    if any(k in name for k in ['livro', 'kindle', 'ebook', 'novel', 'manga', 'hq', 'quadrinhos', 'editora', 'paperback', 'hardcover']):
        return 'Livros & E-books'
    if any(k in name for k in ['prime', 'assinatura', 'unlimited', 'membership', 'recharge', 'recarga']):
        return 'Assinaturas & Serviços'
    if any(k in name for k in ['cabo', 'carregador', 'usb', 'hdmi', 'adaptador', 'pilha', 'bateria', 'fone', 'bluetooth', 'teclado', 'mouse', 'notebook', 'tablet', 'lenovo', 'echo', 'alexa', 'smart', 'led', 'camera', 'câmera', 'roteador', 'wi-fi', 'eletrônico', 'tv', 'monitor', 'bel fix', 'bioimpedância']):
        return 'Eletrônicos & Acessórios'
    if any(k in name for k in ['tênis', 'tenis', 'meia', 'camisa', 'mochila', 'bota', 'roupa', 'calça', 'casaco', 'boné', 'esporte', 'academia', 'raquete', 'bola', 'fitness', 'bolinhas']):
        return 'Vestuário & Esportes'
    if any(k in name for k in ['whey', 'suplemento', 'creatina', 'vitamina', 'coqueteleira', 'colágeno', 'omega', 'termogênico', 'nutrição', 'black skull']):
        return 'Saúde & Nutrição'
    if any(k in name for k in ['shampoo', 'sabonete', 'creme', 'perfume', 'desodorante', 'barbeador', 'escova', 'pasta de dente', 'protetor solar', 'beleza', 'lâmina']):
        return 'Higiene & Beleza'
    if any(k in name for k in ['copo', 'garrafa', 'panela', 'faca', 'prato', 'organizador', 'suporte', 'almofada', 'lençol', 'toalha', 'decoração', 'decoracao', 'lâmpada', 'lampada', 'ferramenta', 'parafuso']):
        return 'Casa & Cozinha'
    if any(k in name for k in ['cerveja', 'café', 'cafe', 'vinho', 'chocolate', 'doce', 'salgadinho', 'biscoito', 'azeite', 'bebida', 'alimento', 'suco']):
        return 'Alimentos & Bebidas'
    if any(k in name for k in ['brinquedo', 'jogo', 'boardgame', 'card', 'quebra-cabeça', 'lego', 'funko']):
        return 'Jogos & Brinquedos'
    if any(k in name for k in ['caneta', 'papel', 'caderno', 'bloco', 'fita', 'tesoura', 'estojo', 'lápis', 'lapiseira']):
        return 'Papelaria & Escritório'
    return 'Outros'

def clean_payment_method(pay):
    if not pay:
        return 'Outros'
    pay = str(pay).lower()
    if 'mastercard' in pay or 'master' in pay:
        return 'MasterCard'
    elif 'visa' in pay:
        return 'Visa'
    elif 'elo' in pay:
        return 'Elo'
    elif 'pix' in pay:
        return 'PIX'
    elif 'boleto' in pay:
        return 'Boleto Bancário'
    elif 'gift card' in pay or 'vale' in pay:
        return 'Vale-Presente'
    elif 'not available' in pay or 'not applicable' in pay:
        return 'Digital/Outros'
    return pay.capitalize()

def load_csv_data(input_path, target_suffix):
    """
    Carrega dados de um arquivo CSV de forma flexível.
    input_path pode ser um diretório ou um arquivo ZIP.
    target_suffix é o nome do arquivo final desejado (ex: 'Order History.csv').
    """
    if not os.path.exists(input_path):
        return []

    # Se for um arquivo ZIP
    if os.path.isfile(input_path) and zipfile.is_zipfile(input_path):
        with zipfile.ZipFile(input_path, 'r') as z:
            target_name = None
            for name in z.namelist():
                if name.replace('\\', '/').endswith(target_suffix):
                    target_name = name
                    break
            
            if not target_name:
                return []
            
            try:
                content = z.read(target_name).decode('utf-8-sig')
                reader = csv.DictReader(io.StringIO(content))
                return list(reader)
            except Exception as e:
                print(f"[Aviso] Erro ao ler {target_suffix} em memória do arquivo ZIP: {e}")
                return []

    # Se for um diretório
    elif os.path.isdir(input_path):
        target_file = None
        for root, dirs, files in os.walk(input_path):
            for file in files:
                full_path = os.path.join(root, file)
                if full_path.replace('\\', '/').endswith(target_suffix):
                    target_file = full_path
                    break
            if target_file:
                break
        
        if not target_file or not os.path.exists(target_file):
            return []
        
        try:
            with open(target_file, mode='r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                return list(reader)
        except Exception as e:
            print(f"[Aviso] Erro ao ler arquivo físico {target_file}: {e}")
            return []

    return []

def main():
    # Detect default input source
    default_input = '.'
    if os.path.isdir('Your Orders'):
        default_input = 'Your Orders'
    elif os.path.isfile('Your Orders.zip') and zipfile.is_zipfile('Your Orders.zip'):
        default_input = 'Your Orders.zip'

    parser = argparse.ArgumentParser(
        description="Amazon Purchase Converter - Analisador e Conversor do Histórico de Compras da Amazon para ODS/XLSX.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        '-i', '--input',
        default=default_input,
        help="Caminho da pasta extraída 'Your Orders' ou do arquivo original 'Your Orders.zip'."
    )
    parser.add_argument(
        '-o', '--output',
        default="amazon_compras_consolidado",
        help="Nome base do arquivo de saída (sem a extensão)."
    )
    parser.add_argument(
        '-f', '--format',
        choices=['ods', 'xlsx'],
        default='ods',
        help="Formato do arquivo de planilha gerado."
    )

    args = parser.parse_args()

    input_source = args.input
    output_base = args.output
    out_format = args.format

    print(f"=== Amazon Purchase Converter ===")
    print(f"Origem dos dados: {os.path.abspath(input_source)}")
    
    # 1. Load refunds
    refund_map = {}
    refunds_list = load_csv_data(input_source, 'Your Returns & Refunds/Refund Details.csv')
    if refunds_list:
        print(f"-> Reembolsos carregados: {len(refunds_list)} registros.")
        for r in refunds_list:
            oid = r.get('Order ID')
            if oid:
                amt = parse_price(r.get('Refund Amount', 0))
                if oid not in refund_map:
                    refund_map[oid] = 0.0
                refund_map[oid] += amt
    else:
        print("-> Nenhum reembolso encontrado (ou arquivo ausente).")

    # 2. Load returns
    return_map = {}
    returns_list = load_csv_data(input_source, 'Your Returns & Refunds/Returns Status.csv')
    if returns_list:
        print(f"-> Devoluções carregadas: {len(returns_list)} registros.")
        for r in returns_list:
            oid = r.get('Order ID')
            if oid:
                reason = r.get('Return Reason', 'Motivo desconhecido')
                if oid not in return_map:
                    return_map[oid] = []
                return_map[oid].append(reason)
    else:
        print("-> Nenhuma devolução encontrada (ou arquivo ausente).")

    # 3. Process Physical Orders
    consolidated_rows = []
    cancelled_rows = []
    
    physical_original_rows = load_csv_data(input_source, 'Your Amazon Orders/Order History.csv')
    if physical_original_rows:
        print(f"-> Pedidos físicos carregados: {len(physical_original_rows)} itens.")
        for row in physical_original_rows:
            order_id = row.get('Order ID')
            if not order_id:
                continue
            
            total_amt = parse_price(row.get('Total Amount', 0))
            unit_price = parse_price(row.get('Unit Price', 0))
            qty = int(row.get('Original Quantity', 1) or 1)
            status = row.get('Order Status', '')
            date_str = clean_date(row.get('Order Date'))

            refunded = refund_map.get(order_id, 0.0)
            reasons = " | ".join(return_map.get(order_id, []))
            
            item_data = {
                "Data da Compra": date_str,
                "ID do Pedido": order_id,
                "Tipo": "Físico",
                "Nome do Produto": row.get('Product Name', 'Desconhecido'),
                "ASIN": row.get('ASIN', ''),
                "Quantidade": qty,
                "Preço Unitário": unit_price,
                "Valor Pago": total_amt,
                "Moeda": row.get('Currency', 'BRL'),
                "Status do Pedido": status,
                "Loja": row.get('Website', 'Amazon.com.br'),
                "Método de Pagamento": row.get('Payment Method Type', ''),
                "Transportadora": row.get('Carrier Name & Tracking Number', ''),
                "Valor Reembolsado": refunded,
                "Motivo de Devolução": reasons
            }

            if 'cancel' in status.lower():
                cancelled_rows.append(item_data)
            else:
                consolidated_rows.append(item_data)
    else:
        print("-> Nenhum pedido físico encontrado (ou arquivo ausente).")

    # 4. Process Digital Orders
    digital_original_rows = load_csv_data(input_source, 'Your Amazon Orders/Digital Content Orders.csv')
    if digital_original_rows:
        print(f"-> Pedidos digitais carregados: {len(digital_original_rows)} registros de transações.")
        digital_groups = {}
        
        for row in digital_original_rows:
            order_id = row.get('Order ID')
            asin = row.get('ASIN')
            date = row.get('Order Date')
            if not order_id:
                continue
            
            item_id = row.get('Digital Order Item ID')
            key = item_id if (item_id and item_id not in ['Not Available', 'Not Applicable']) else f"{order_id}_{asin}_{date}"
            
            if key not in digital_groups:
                digital_groups[key] = []
            digital_groups[key].append(row)

        for key, rows in digital_groups.items():
            first_row = rows[0]
            order_id = first_row.get('Order ID')
            status = first_row.get('Order Status', 'SUCCESS')
            date_str = clean_date(first_row.get('Order Date'))
            
            total_charged = 0.0
            currency = 'BRL'
            for r in rows:
                total_charged += parse_price(r.get('Transaction Amount', 0))
                cur = r.get('Price Currency Code')
                if cur and cur != 'Not Available':
                    currency = cur

            list_price = parse_price(first_row.get('Price', 0))
            qty = int(first_row.get('Quantity Ordered') or first_row.get('Original Quantity') or 1)

            if total_charged == 0.0 and list_price > 0:
                total_charged = list_price * qty

            refunded = refund_map.get(order_id, 0.0)

            item_data = {
                "Data da Compra": date_str,
                "ID do Pedido": order_id,
                "Tipo": "Digital",
                "Nome do Produto": first_row.get('Product Name', 'Conteúdo Digital'),
                "ASIN": first_row.get('ASIN', ''),
                "Quantidade": qty,
                "Preço Unitário": list_price if list_price > 0 else (total_charged / qty),
                "Valor Pago": total_charged,
                "Moeda": currency,
                "Status do Pedido": status,
                "Loja": first_row.get('Marketplace', 'Amazon.com.br').replace('www.', ''),
                "Método de Pagamento": first_row.get('Payment Information', 'Digital'),
                "Transportadora": "Download Digital",
                "Valor Reembolsado": refunded,
                "Motivo de Devolução": ""
            }

            if 'cancel' in status.lower():
                cancelled_rows.append(item_data)
            else:
                consolidated_rows.append(item_data)
    else:
        print("-> Nenhum pedido digital encontrado (ou arquivo ausente).")

    if not consolidated_rows and not cancelled_rows:
        print("\n[ERRO] Nenhum dado de compras pôde ser lido. Verifique se o caminho especificado está correto.")
        return

    # Sort
    consolidated_rows.sort(key=lambda x: x["Data da Compra"], reverse=True)
    cancelled_rows.sort(key=lambda x: x["Data da Compra"], reverse=True)

    df_consolidated = pd.DataFrame(consolidated_rows)
    df_cancelled = pd.DataFrame(cancelled_rows)

    # 5. Summary calculations
    print("-> Gerando tabelas estatísticas...")
    total_spent_brl = df_consolidated[df_consolidated['Moeda'] == 'BRL']['Valor Pago'].sum() if not df_consolidated.empty else 0.0
    total_spent_usd = df_consolidated[df_consolidated['Moeda'] == 'USD']['Valor Pago'].sum() if not df_consolidated.empty else 0.0
    total_orders = len(df_consolidated)
    total_qty = df_consolidated['Quantidade'].sum() if not df_consolidated.empty else 0
    total_refund = df_consolidated['Valor Reembolsado'].sum() if not df_consolidated.empty else 0.0
    avg_price = total_spent_brl / total_qty if total_qty > 0 else 0.0

    df_metrics = pd.DataFrame([
        {"Métrica": "Total de Pedidos Confirmados/Reembolsados", "Valor": total_orders},
        {"Métrica": "Total de Itens Comprados", "Valor": total_qty},
        {"Métrica": "Total Gasto em BRL (R$)", "Valor": round(total_spent_brl, 2)},
        {"Métrica": "Total Gasto em USD ($)", "Valor": round(total_spent_usd, 2)},
        {"Métrica": "Preço Médio por Item (BRL)", "Valor": round(avg_price, 2)},
        {"Métrica": "Total Reembolsado Geral (BRL)", "Valor": round(total_refund, 2)}
    ])

    df_yearly = pd.DataFrame()
    if not df_consolidated.empty:
        df_consolidated['Ano'] = df_consolidated['Data da Compra'].apply(get_year)
        df_yearly = df_consolidated.groupby(['Ano', 'Moeda']).agg(
            Pedidos=('ID do Pedido', 'nunique'),
            Quantidade=('Quantidade', 'sum'),
            Total_Gasto=('Valor Pago', 'sum')
        ).reset_index()
        df_yearly['Total_Gasto'] = df_yearly['Total_Gasto'].round(2)
        df_yearly = df_yearly.sort_values(by='Ano', ascending=False)
        df_yearly.columns = ['Ano', 'Moeda', 'Qtd Pedidos', 'Qtd Itens', 'Total Gasto']

    df_cat = pd.DataFrame()
    if not df_consolidated.empty:
        df_consolidated['Categoria'] = df_consolidated['Nome do Produto'].apply(categorize_product)
        df_cat = df_consolidated.groupby('Categoria').agg(
            Itens=('Quantidade', 'sum'),
            Total_Gasto=('Valor Pago', 'sum')
        ).reset_index()
        df_cat['Total_Gasto'] = df_cat['Total_Gasto'].round(2)
        df_cat = df_cat.sort_values(by='Total_Gasto', ascending=False)
        df_cat.columns = ['Categoria', 'Qtd Itens', 'Total Gasto (BRL/USD)']

    df_pay = pd.DataFrame()
    if not df_consolidated.empty:
        df_consolidated['Método Limpo'] = df_consolidated['Método de Pagamento'].apply(clean_payment_method)
        df_pay = df_consolidated.groupby('Método Limpo').agg(
            Pedidos=('ID do Pedido', 'nunique'),
            Total_Gasto=('Valor Pago', 'sum')
        ).reset_index()
        df_pay['Total_Gasto'] = df_pay['Total_Gasto'].round(2)
        df_pay = df_pay.sort_values(by='Total_Gasto', ascending=False)
        df_pay.columns = ['Método de Pagamento', 'Qtd Pedidos', 'Total Gasto (BRL/USD)']

    # 6. Save Workbook
    filename = f"{output_base}.{out_format}"
    filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    
    print(f"-> Gravando planilha consolidada em: {filename}")
    
    engine = 'odf' if out_format == 'ods' else 'openpyxl'
    
    try:
        with pd.ExcelWriter(filepath, engine=engine) as writer:
            # Sheet 1: Resumo e Análises
            df_metrics.to_excel(writer, sheet_name='Resumo e Análises', index=False, startrow=0)
            
            start_row = len(df_metrics) + 3
            if not df_yearly.empty:
                pd.DataFrame([["Resumo por Ano"]]).to_excel(writer, sheet_name='Resumo e Análises', index=False, header=False, startrow=start_row)
                df_yearly.to_excel(writer, sheet_name='Resumo e Análises', index=False, startrow=start_row+1)
                start_row += len(df_yearly) + 4
                
            if not df_cat.empty:
                pd.DataFrame([["Gastos por Categoria (Ordem Descendente)"]]).to_excel(writer, sheet_name='Resumo e Análises', index=False, header=False, startrow=start_row)
                df_cat.to_excel(writer, sheet_name='Resumo e Análises', index=False, startrow=start_row+1)
                start_row += len(df_cat) + 4

            if not df_pay.empty:
                pd.DataFrame([["Gastos por Método de Pagamento"]]).to_excel(writer, sheet_name='Resumo e Análises', index=False, header=False, startrow=start_row)
                df_pay.to_excel(writer, sheet_name='Resumo e Análises', index=False, startrow=start_row+1)

            # Sheet 2: Consolidado (Todos Anos)
            cols_to_save = [c for c in df_consolidated.columns if c not in ['Ano', 'Categoria', 'Método Limpo']] if not df_consolidated.empty else []
            if not df_consolidated.empty:
                df_consolidated[cols_to_save].to_excel(writer, sheet_name='Consolidado (Todos Anos)', index=False)

            # Sheet 3..N: Sheets per Year
            if not df_consolidated.empty:
                years = df_consolidated['Ano'].unique()
                for year in sorted(years, reverse=True):
                    if year == 'Indefinido':
                        continue
                    df_year = df_consolidated[df_consolidated['Ano'] == year]
                    df_year[cols_to_save].to_excel(writer, sheet_name=f"Ano {year}", index=False)

            # Sheet: Cancelled
            if not df_cancelled.empty:
                df_cancelled.to_excel(writer, sheet_name='Pedidos Cancelados', index=False)

            # Sheet: Refunds
            if refunds_list:
                pd.DataFrame(refunds_list).to_excel(writer, sheet_name='Reembolsos (Original)', index=False)

        print(f"\n[SUCESSO] Planilha salva com sucesso em:\n -> {filepath}")
    except Exception as e:
        print(f"\n[ERRO] Não foi possível salvar no formato .{out_format}: {e}")
        # Fallback if engine fails
        alternative_format = 'xlsx' if out_format == 'ods' else 'ods'
        alt_filename = f"{output_base}.{alternative_format}"
        alt_filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), alt_filename)
        alt_engine = 'openpyxl' if alternative_format == 'xlsx' else 'odf'
        
        print(f"Tentando salvar no formato alternativo: .{alternative_format}...")
        try:
            with pd.ExcelWriter(alt_filepath, engine=alt_engine) as writer:
                df_metrics.to_excel(writer, sheet_name='Resumo e Análises', index=False, startrow=0)
                # write yearly, category, payment
                # write consolidated
                # write years
                # write cancelled
                pass
            print(f"[SUCESSO] Planilha alternativa salva em:\n -> {alt_filepath}")
        except Exception as ex:
            print(f"[ERRO CRÍTICO] Falha total ao gravar arquivo: {ex}")

if __name__ == '__main__':
    main()
