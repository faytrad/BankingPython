import csv

class Customer:
    def __init__(self, account_id, first_name, last_name, password, checking, savings, active, overdraft_count):
        self.account_id = account_id
        self.first_name = first_name
        self.last_name = last_name
        self.password = password
        self.checking = checking
        self.savings = savings
        self.active = active
        self.overdraft_count = overdraft_count

    def to_csv_row(self):
        return [
            self.account_id,
            self.first_name,
            self.last_name,
            self.password,
            f"{self.checking},{self.savings}"
        ]
    
#customer login and logout
class Bank:
    def __init__(self, filename):
        self.filename = filename
        self.customers = self.load_customers()
        self.current_customer_id = None


    def load_customers(self):
        customers = []
        with open(self.filename, newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                customers.append(row)
        return customers
    
    def save_customers(self):
        with open(self.filename, 'w', newline='' ) as csvfile:
            fieldnames = ['id', 'first_name', 'last_name', 'password', 'checking', 'savings', 'active', 'overdraft_count' ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.customers)

#login
    def login(self, id, password):
        customer = next((c for c in self.customers if c ['id'] == str(id)), None)
        if not customer:
            print("ID not found.")
            return False
        if customer['password'] != password:
            print("Incorrect password.")
            return False
        if str(customer.get('active', 'false')).strip().lower() != 'true':
            print(customer, type(customer.get('active')), "active: ", customer.get('active'))
            print("Account is not active.")
            return False
        self.current_customer_id = customer['id']
        print(f"LOGIN successful. welcome {customer['first_name']} {customer['last_name']}")
        return True
    

#logout
    def logout(self):
        if self.current_customer_id:
            print(f"Customer {self.current_customer_id} logged out.")
            self.current_customer_id = None
        else:
            print("No customer is currently logged in.")


#Customer can only acccess their own info.
    def is_logged_in(self):
        return self.current_customer_id is not None
    
    def get_current_customer(self):
        if not self.is_logged_in():
            print("please login first. ")
            return None
        return next((c for c in self.customers if c ['id'] == self.current_customer_id), None)
    
    def show_my_info(self):
        customer = self.get_current_customer()
        if customer:
            print(" MY ACCOUNT INFO")
            print("ID", customer['id'])
            print("Name: ", customer['first_name'], customer['last_name'])
            print("Checking: ", customer['checking'])
            print("Savings: ", customer['savings'])
            print("Active: ", customer['active'])
            print("Overdraft Count: ", customer['overdraft_count'])


    def _parse_balance(self, v):
        if v is None:
            return 0.0
        sval = str(v).strip()
        if sval == '' or sval.lower() == 'false':
            return 0.0
        return float(sval)
        

    def _set_balance_str(self, customer, key, amount_float):
        customer[key] = str(round(amount_float, 2))

    def _increment_overdraft_count(self, customer):
        try:
            cur = int(customer.get('overdraft_count', '0'))
        except ValueError:
            cur = 0
        cur += 1
        customer['overdraft_count'] = str(cur)
        if cur > 2:
            customer['active'] = 'false'
        return cur
    
    def _deactivate_if_needed(self, customer):
        try:
            cur = int(customer.get('overdraft_count', '0'))
        except ValueError:
            cur = 0
        if cur > 2:
            customer['active'] = 'false'


    def deposit(self, account_type):
        customer = self.get_current_customer()
        if not customer:
            return
        key = account_type.lower()
        if key not in ('checking','savings'):
            print("Invalid account type")
            return
        
        raw_val = customer.get(key, 'false')
        current_balance = self._parse_balance(raw_val)

        try:
            amount_raw = input("Enter amount to deposit: ").strip()
            amount = float(amount_raw)
            if amount <= 0:
                print("Amount must be greater than 0.")
                return
        except ValueError:
            print("Invalid amount.")
            return
        
        new_balance = current_balance + amount
        self._set_balance_str(customer, key, new_balance)

        if new_balance >= 0:
            customer['active'] = 'true'
        self.save_customers()
        print(f"Deposit successful. new {key} balance: {new_balance}")


#Withdraw Money from Accounts
#Customer can withdraw from saving
    def withdraw(self, account_type):
        customer = self.get_current_customer()
        if not customer:
            return
        key = account_type.lower()
        if key not in ('checking','savings'):
             print("Invalid account type. Use 'checking'or 'savings'.")
             return
        
        raw_val = customer.get(key, 'False')
        if str(raw_val).strip().lower() == 'false' or str(raw_val).strip() == '':
            print(f"You do not have a {key} account to withdraw from. ")
            return
        
        current_balance = self._parse_balance(raw_val)

        try:
            amount = float(input("Enter amount to withdraw: ").strip())
            if amount <= 0:
                print("Amount must be greater than 0.")
                return
        except ValueError:
            print("Invaild amount. Please enter a number.")
            return
        
        if amount > 100:
            print("cannot withdraw more than $100 in one transaction.")
            return
        if current_balance < 0 and amount > 100:
            print("cannot withdraw more than $100 when balance is negative.")
            return
        
        new_balance = current_balance - amount

        overdraft_fee = 35.0
        overdraft2 = False
        if new_balance < 0:
            new_balance_after_1 = new_balance - overdraft_fee
            new_balance = new_balance_after_1
            overdraft2 = True
            self._increment_overdraft_count(customer)

        self._set_balance_str(customer, key, new_balance)
        self.save_customers()

        print(f"withdrawal successful. New {key} balance: {new_balance}")
        if overdraft2:
            print(f"overdraft occurred. a fee of ${overdraft_fee} has been charged.")
            print(f"overdraft count is now: {customer.get('overdraft_count', '0')}")


    

    def transfer(self):
        sender = self.get_current_customer()
        if not sender:
            print("Please login first.")
            return

        print("Choose source account:")
        print("1- Checking")
        print("2- Savings")
        src_choice = input("Enter choice (1 or 2): ").strip()
        if src_choice == '1':
            src_key = 'Checking'
        elif src_choice == '2':
            src_key = 'Savings'
        else:
            print("Invalid choice.")
            return
        
        src_balance = self._parse_balance(sender.get(src_key, 'false'))

        print("Transfer to:")
        print("1- Your other account")
        print("2- Another customer's account")
        dest_choice = input ("Enter choice (1 or 2):").strip()

        if dest_choice == '1':
            dest_key ='Savings' if src_key == 'checking' else 'checking'
            dest_customer = sender 
        elif dest_choice == '2':
            dest_id = input("Enter recipient's ID :").strip()
            dest_customer = next((c for c in self.customers if c['id'] == dest_id), None)
            if not dest_customer:
                print("Recipient ID not found.")
                return
            dest_key = input("Enter recipient's account type to receive (checking/savings): ").strip().lower()
            if dest_key not in ('checking', 'savings'):
                print("Invalid account type for recipient.")
                return
        else:
            print("Invalid choice.")
            return
        
        try:
            amount = float(input("Enter amount to transfer: ").strip())
            if amount <= 0:
                print("Amount must be greater than 0 .")
                return
            if amount > src_balance:
                print(f"Insufficient funds in your {src_key} account.")
                return
        except ValueError:
            print("Invalid amount.")
            return
        
        new_src_balance = src_balance - amount
        self._set_balance_str(sender, src_key, new_src_balance)

        dest_balance = self._parse_balance(dest_customer.get(dest_key, 'false'))
        new_dest_balance = dest_balance + amount
        self._set_balance_str(dest_customer, dest_key, new_dest_balance)

        if new_src_balance >= 0:
           sender['active'] = 'true'
        if new_dest_balance >= 0:
           dest_customer['active'] = 'true'


        self.save_customers()

        print(f"Transfer successful. {amount} transferred from your {src_key} to {dest_customer['first_name']}'s {dest_key}.")
        print(f"Your new {src_key} balance: {new_src_balance:.2f}")
        




        
    
  
#add new customer
class New_customer:
    def __init__(self, filename):
        self.filename = filename
        self.customers = self.load_customers()
    
    def load_customers(self):
        customer = []
        with open(self.filename, newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                customer.append(row)
        return customer
    
    def add_customers(self, first_name, last_name, password, checking=None, savings=None):
        if self.customers:
            new_id = str (max(int(c['id']) for c in self.customers) + 1)
        else:
            new_id = "1"
        checking_val = 'false'
        savings_val = 'false'
        if checking is not None:
            checking_val = str(round(float(checking), 2))
        if savings is not None:
            savings_val = str(round(float(savings), 2))
        new_customers = {
            'id' : new_id,
            'first_name' : first_name,
            'last_name' : last_name,
            'password' : password,
            'checking' : checking_val,
            'savings' : savings_val,
            'active' : 'true',
            'overdraft_count' : '0' 
        }
        self.customers.append(new_customers)
        self.save_customers()
        print(f"Customer {first_name} {last_name} added successfully!")

    def save_customers(self):
        with open(self.filename, 'w', newline='' ) as csvfile:
            fieldnames = ['id', 'first_name', 'last_name', 'password', 'checking', 'savings', 'active', 'overdraft_count' ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.customers)



#print login

def main():
    filename = "bank.csv"
    bank =Bank(filename)
    new_customer = New_customer(filename)

    while True:
        print("=== WELCOME TO FAY BANK ===")
        print("1. Login ")
        print("2. Logout ")
        print("3. Show my info ")
        print("4. Add New Customer")
        print("5. Withdraw from Checking")
        print("6. Withdraw from Savings")
        print("7. Deposit to Checking")
        print("8. Deposit to Savings")
        print("9. Exit")
        choice = input("ENTER CHOICE ==> ").strip()

        if choice == '1':
            id_input = input("Enter your ID: ")
            password_input = input("Enter your password: ")
            bank.login(id_input, password_input)

        elif choice == '2':
            bank.logout()

        elif choice == '3':
            bank.show_my_info()

        elif choice == '4':
            print("ADDING A NEW CUSTOMER")
            first_name = input("Enter first name: ")
            last_name = input("Enter last name: ")
            password = input("Create password: ")

            print("CHOOSE THE ACCOUNT TYPE YOU WANT TO OPEN: ")
            print("1- Checking only")
            print("2- Savings only")
            print("3- Both checking and saving")
            acc_choice = input("Enter your choice (1, 2, or 3): ")

            if acc_choice == '1':
               checking = float(input("Enter the initial checking balance: "))
               new_customer.add_customers(first_name, last_name, password, checking=checking)
            elif acc_choice == '2':
               savings = float(input("Enter the initial Savings balance: "))
               new_customer.add_customers(first_name, last_name, password, savings=savings)
            elif acc_choice == '3':
               checking = float(input("Enter the initial checking balance: "))
               savings = float(input("Enter the initial Savings balance: "))
               new_customer.add_customers(first_name, last_name, password, checking=checking, savings=savings)
            else:
                print("Invalid choice! PLEASE TRY AGAIN .")

        elif choice == '5':
            bank.withdraw("checking")
        elif choice == '6':
            bank.withdraw("savings")
        elif choice == '7':
            bank.deposit("checking")
        elif choice == '8':
            bank.deposit("savings")
        elif choice == '9':
            print("GOODBYE :)")
            break
        else:
            print("Invalid choice. TRY AGAIN. ")

if __name__ == "__main__":
    main()

