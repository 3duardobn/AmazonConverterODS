# Amazon Purchase Converter

Este projeto contém um utilitário de linha de comando (CLI) em Python para analisar, consolidar e converter o histórico de compras exportado da Amazon para uma planilha formatada `.ods` (ou `.xlsx`) pronta para o Google Sheets.

## Funcionalidades

- **Extração em Memória (ZIP)**: Permite ler os arquivos diretamente do arquivo compactado `Your Orders.zip` sem precisar extrair nada no disco.
- **Consolidação Inteligente**: Combina compras físicas e digitais em uma única lista cronológica.
- **Deduplicação de Itens Digitais**: Une registros split de compras digitais (preço base + taxas) computando os valores reais.
- **Filtro de Cancelamentos**: Move automaticamente pedidos cancelados para a aba `Pedidos Cancelados`.
- **Aba de Análise Integrada**: Gera resumos de despesas gerais, gastos anuais, ranking de categorias e métodos de pagamento.
- **Divisão por Ano**: Separa as planilhas consolidadas em abas por ano (e.g. `Ano 2024`, `Ano 2023`).

## Como Usar

### Instalação de Dependências

Instale os pacotes requeridos:

```bash
pip install pandas odfpy openpyxl
```

### Executando com Pasta Extraída

Se você tem a pasta `Your Orders/` extraída no mesmo diretório:

```bash
python3 amazon_converter.py
```

### Executando Diretamente com o ZIP

Se você prefere converter diretamente usando o arquivo ZIP exportado da Amazon:

```bash
python3 amazon_converter.py -i Your Orders.zip
```

### Argumentos da CLI (Ajuda)

Para ver todos os argumentos e opções disponíveis:

```bash
python3 amazon_converter.py --help
```

Opções de argumentos:
- `-i`, `--input`: Caminho para a pasta ou arquivo ZIP (auto-detecta por padrão).
- `-o`, `--output`: Nome base da planilha gerada (padrão: `amazon_compras_consolidado`).
- `-f`, `--format`: Formato do arquivo (`ods` ou `xlsx`, padrão: `ods`).

## Licença

Este projeto está licenciado sob a licença MIT - consulte o arquivo [LICENSE](LICENSE) para obter detalhes.
