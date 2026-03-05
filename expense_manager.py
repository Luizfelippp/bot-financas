import json
import os
from datetime import datetime, date

class ExpenseAI:
    def __init__(self, filename='expenses.json'):
        self.filename = filename
        self.expenses = self.load_data()
        
        # "Cérebro" simples da IA para categorização automática
        self.category_keywords = {
            'Alimentacao': ['almoco', 'jantar', 'lanche', 'mercado', 'restaurante', 'ifood', 'pizza', 'cafe', 'padaria', 'feira'],
            'Transporte': ['uber', '99', 'taxi', 'gasolina', 'onibus', 'metro', 'combustivel', 'estacionamento', 'passagem'],
            'Moradia': ['aluguel', 'condominio', 'iptu', 'reforma', 'manutencao', 'decoracao'],
            'Contas': ['luz', 'agua', 'internet', 'celular', 'gas', 'tv a cabo', 'streaming'],
            'Lazer': ['cinema', 'jogo', 'netflix', 'spotify', 'show', 'viagem', 'bar', 'festa', 'passeio'],
            'Saude': ['farmacia', 'medico', 'dentista', 'remedio', 'academia', 'plano de saude', 'exame'],
            'Educacao': ['curso', 'livro', 'faculdade', 'escola', 'material escolar', 'palestra'],
            'Vestuario': ['roupa', 'sapato', 'acessorio', 'tenis', 'bolsa'],
            'Cuidados Pessoais': ['cabeleireiro', 'barbeiro', 'cosmetico', 'perfume', 'manicure']
        }

    def load_data(self):
        """Carrega os dados do arquivo JSON se existir."""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

    def save_data(self):
        """Salva os dados no arquivo JSON."""
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.expenses, f, indent=4, ensure_ascii=False)
        except IOError as e:
            print(f"Erro ao salvar dados: {e}")

    def predict_category(self, description):
        """Tenta prever a categoria baseada na descrição (Lógica simples de IA)."""
        desc_lower = description.lower()
        for category, keywords in self.category_keywords.items():
            for keyword in keywords:
                if keyword in desc_lower:
                    return category
        return "Outros"

    def add_expense(self):
        print("\n--- Adicionar Novo Gasto ---")
        try:
            amount = float(input("Valor (R$): ").replace(',', '.'))
        except ValueError:
            print("Valor inválido. Tente novamente.")
            return

        description = input("Descrição (ex: Almoço, Uber, Luz): ")
        
        # Sugestão automática de categoria
        suggested_category = self.predict_category(description)
        print(f"Categoria sugerida: [{suggested_category}]")
        
        confirm = input("Pressione ENTER para aceitar ou digite uma nova categoria: ").strip()
        category = confirm if confirm else suggested_category

        expense = {
            'amount': amount,
            'description': description,
            'category': category,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'timestamp': datetime.now().timestamp() # Útil para ordenação precisa
        }

        self.expenses.append(expense)
        self.save_data()
        print("✅ Gasto registrado com sucesso!")

    def api_add_expense(self, amount, description):
        """Método para adicionar gasto via Site/API"""
        category = self.predict_category(description)
        expense = {
            'amount': amount,
            'description': description,
            'category': category,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'timestamp': datetime.now().timestamp()
        }
        self.expenses.append(expense)
        self.save_data()
        return expense

    def get_totals(self):
        """Calcula os totais do dia, semana e mês."""
        today = date.today()
        current_week = today.isocalendar()[1] # Número da semana no ano
        current_month = today.month
        current_year = today.year

        total_day = 0.0
        total_week = 0.0
        total_month = 0.0

        print("\n--- 📊 Relatório de Gastos ---")
        
        for item in self.expenses:
            item_date = datetime.strptime(item['date'], '%Y-%m-%d').date()
            amount = item['amount']

            # Filtro do Ano (para garantir que não somamos janeiro do ano passado com janeiro deste ano)
            if item_date.year == current_year:
                # Total do Mês
                if item_date.month == current_month:
                    total_month += amount
                
                # Total da Semana
                if item_date.isocalendar()[1] == current_week:
                    total_week += amount
                
                # Total do Dia
                if item_date == today:
                    total_day += amount

        print(f"📅 Hoje ({today.strftime('%d/%m')}):      R$ {total_day:.2f}")
        print(f"🗓️  Esta Semana (Semana {current_week}): R$ {total_week:.2f}")
        print(f"📆 Este Mês ({today.strftime('%B')}):    R$ {total_month:.2f}")
        print("------------------------------")

    def api_get_totals(self):
        """Retorna os totais calculados para o Site"""
        today = date.today()
        current_week = today.isocalendar()[1]
        current_month = today.month
        current_year = today.year

        totals = {'day': 0.0, 'week': 0.0, 'month': 0.0}

        for item in self.expenses:
            try:
                item_date = datetime.strptime(item['date'], '%Y-%m-%d').date()
                amount = item['amount']

                if item_date.year == current_year:
                    if item_date.month == current_month:
                        totals['month'] += amount
                    if item_date.isocalendar()[1] == current_week:
                        totals['week'] += amount
                    if item_date == today:
                        totals['day'] += amount
            except:
                continue
        
        return totals

    def list_expenses(self):
        """Lista os últimos 10 gastos."""
        print("\n--- Últimos 10 Gastos ---")
        # Ordena por data (mais recente primeiro)
        sorted_expenses = sorted(self.expenses, key=lambda x: x['timestamp'], reverse=True)
        
        if not sorted_expenses:
            print("Nenhum gasto registrado.")
            return

        print(f"{'DATA':<12} | {'CATEGORIA':<15} | {'VALOR':<10} | {'DESCRIÇÃO'}")
        print("-" * 60)
        
        for item in sorted_expenses[:10]:
            formatted_date = datetime.strptime(item['date'], '%Y-%m-%d').strftime('%d/%m/%Y')
            print(f"{formatted_date:<12} | {item['category']:<15} | R$ {item['amount']:<7.2f} | {item['description']}")

    def delete_expense(self):
        """Permite ao usuário excluir um gasto."""
        print("\n--- 🗑️  Excluir Gasto ---")
        
        if not self.expenses:
            print("Nenhum gasto para excluir.")
            return

        # Ordena por data para mostrar os mais recentes primeiro
        sorted_expenses = sorted(self.expenses, key=lambda x: x['timestamp'], reverse=True)
        
        print("Qual gasto você deseja excluir?")
        print(f"{'Nº':<4} | {'DATA':<12} | {'CATEGORIA':<15} | {'VALOR':<10} | {'DESCRIÇÃO'}")
        print("-" * 70)
        
        for i, item in enumerate(sorted_expenses):
            formatted_date = datetime.strptime(item['date'], '%Y-%m-%d').strftime('%d/%m/%Y')
            print(f"{(i + 1):<4} | {formatted_date:<12} | {item['category']:<15} | R$ {item['amount']:<7.2f} | {item['description']}")
        
        print("-" * 70)

        try:
            choice_str = input("Digite o número do gasto para excluir (ou 0 para cancelar): ")
            choice = int(choice_str)

            if choice == 0:
                print("Operação cancelada.")
                return
            
            if 1 <= choice <= len(sorted_expenses):
                # Pega o item a ser removido da lista ordenada
                expense_to_delete = sorted_expenses[choice - 1]
                
                # Remove o item da lista original
                self.expenses.remove(expense_to_delete)
                self.save_data()
                print("✅ Gasto excluído com sucesso!")
            else:
                print("Número inválido. Tente novamente.")

        except ValueError:
            print("Entrada inválida. Por favor, digite um número.")

    def api_delete_expense(self, index):
        """Remove um gasto pelo índice (para o Site)"""
        # Ordena para garantir que o índice bata com a visualização
        sorted_expenses = sorted(self.expenses, key=lambda x: x['timestamp'], reverse=True)
        if 0 <= index < len(sorted_expenses):
            item_to_remove = sorted_expenses[index]
            self.expenses.remove(item_to_remove)
            self.save_data()
            return True
        return False

    def run(self):
        while True:
            print("\n=== 🤖 CONTROLE DE GASTOS INTELIGENTE ===")
            print("1. Adicionar Gasto")
            print("2. Ver Totais (Dia/Semana/Mês)")
            print("3. Listar Últimos Gastos")
            print("4. Excluir Gasto")
            print("5. Sair")
            
            choice = input("Escolha uma opção: ")

            if choice == '1': self.add_expense()
            elif choice == '2': self.get_totals()
            elif choice == '3': self.list_expenses()
            elif choice == '4': self.delete_expense()
            elif choice == '5':
                print("Saindo... Até logo!")
                break
            else:
                print("Opção inválida.")

if __name__ == "__main__":
    # Configuração de localidade para datas (opcional, pode depender do SO)
    try:
        import locale
        locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
    except:
        pass # Segue padrão do sistema se falhar

    app = ExpenseAI()
    app.run()