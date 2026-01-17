import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import mysql.connector
from mysql.connector import Error
import re
from datetime import datetime
import sys
import config  # Import configuration

class EmployeeManagementSystem:
    """Command-line version"""
    def __init__(self):
        self.connection = None
        self.cursor = None
        self.regex = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        self.phone_pattern = re.compile(r'^(?:(?:\+|0{0,2})91(\s*[\-]\s*)?|[0]?)?[789]\d{9}$')
        self.connect_db()
        
    def connect_db(self):
        """Establish database connection with error handling"""
        try:
            self.connection = mysql.connector.connect(
                host=config.DB_CONFIG['host'],
                user=config.DB_CONFIG['user'],
                password=config.DB_CONFIG['password'],
                database=config.DB_CONFIG['database'],
                autocommit=True
            )
            self.cursor = self.connection.cursor(buffered=True)
            print("Database connection established successfully!")
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            print("Please ensure MySQL is running and credentials are correct.")
            sys.exit(1)
    
    def clear_screen(self):
        """Clear terminal screen cross-platform"""
        import os
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def validate_email(self, email):
        """Validate email format"""
        return re.fullmatch(self.regex, email) is not None
    
    def validate_phone(self, phone):
        """Validate phone number format"""
        return self.phone_pattern.match(phone) is not None
    
    def check_employee_exists(self, employee_id=None, employee_name=None):
        """Check if employee exists by ID or name"""
        try:
            if employee_id:
                query = 'SELECT COUNT(*) FROM empdata WHERE Id = %s'
                data = (employee_id,)
            elif employee_name:
                query = 'SELECT COUNT(*) FROM empdata WHERE Name = %s'
                data = (employee_name,)
            else:
                return False
                
            self.cursor.execute(query, data)
            result = self.cursor.fetchone()
            return result[0] > 0
        except Error as e:
            print(f"Database error: {e}")
            return False
    
    def add_employee(self):
        """Add new employee record"""
        self.clear_screen()
        print("{:>60}".format("-->> Add Employee Record <<--\n"))
        
        while True:
            emp_id = input("Enter Employee ID: ").strip()
            if self.check_employee_exists(employee_id=emp_id):
                print("Employee ID already exists! Please use a different ID.")
                continue
            break
        
        while True:
            name = input("Enter Employee Name: ").strip()
            if len(name) < 2:
                print("Name must be at least 2 characters long.")
                continue
            if self.check_employee_exists(employee_name=name):
                print("Employee name already exists! Please use a different name.")
                continue
            break
        
        while True:
            email = input("Enter Employee Email ID: ").strip()
            if not self.validate_email(email):
                print("Invalid email format! Please enter a valid email.")
                continue
            break
        
        while True:
            phone = input("Enter Employee Phone No.: ").strip()
            if not self.validate_phone(phone):
                print("Invalid phone number! Please enter a valid Indian phone number.")
                continue
            break
        
        address = input("Enter Employee Address: ").strip()
        
        while True:
            post = input("Enter Employee Post: ").strip()
            if not post:
                print("Post cannot be empty!")
                continue
            break
        
        while True:
            try:
                salary = float(input("Enter Employee Salary: ").strip())
                if salary <= 0:
                    print("Salary must be greater than 0!")
                    continue
                break
            except ValueError:
                print("Please enter a valid number for salary!")
        
        try:
            # Add joining date
            joining_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            query = '''INSERT INTO empdata 
                      (Id, Name, Email_Id, Phone_no, Address, Post, Salary, Joining_Date) 
                      VALUES (%s, %s, %s, %s, %s, %s, %s, %s)'''
            
            data = (emp_id, name, email, phone, address, post, salary, joining_date)
            
            self.cursor.execute(query, data)
            self.connection.commit()
            
            print(f"\n✓ Employee '{name}' added successfully!")
            print(f"  Employee ID: {emp_id}")
            print(f"  Joining Date: {joining_date}")
            
        except Error as e:
            print(f"Error adding employee: {e}")
        
        input("\nPress Enter to continue...")
        self.menu()
    
    def display_employees(self):
        """Display all employee records"""
        self.clear_screen()
        print("{:>60}".format("-->> Display Employee Records <<--\n"))
        
        try:
            query = '''SELECT Id, Name, Email_Id, Phone_no, Address, Post, 
                      Salary, DATE(Joining_Date) FROM empdata 
                      ORDER BY Joining_Date DESC'''
            
            self.cursor.execute(query)
            employees = self.cursor.fetchall()
            
            if not employees:
                print("No employee records found!")
            else:
                print(f"Total Employees: {len(employees)}\n")
                print("-" * 100)
                print(f"{'ID':<10} {'Name':<20} {'Email':<25} {'Phone':<15} {'Post':<15} {'Salary':>10}")
                print("-" * 100)
                
                for emp in employees:
                    print(f"{emp[0]:<10} {emp[1]:<20} {emp[2]:<25} {emp[3]:<15} "
                          f"{emp[5]:<15} ₹{emp[6]:>9,.2f}")
                print("-" * 100)
                
        except Error as e:
            print(f"Error fetching employee records: {e}")
        
        input("\nPress Enter to continue...")
        self.menu()
    
    def update_employee(self):
        """Update employee record"""
        self.clear_screen()
        print("{:>60}".format("-->> Update Employee Record <<--\n"))
        
        emp_id = input("Enter Employee ID to update: ").strip()
        
        if not self.check_employee_exists(employee_id=emp_id):
            print("Employee record not found!")
            input("\nPress Enter to continue...")
            self.menu()
            return
        
        # Display current information
        try:
            query = "SELECT Name, Email_Id, Phone_no, Address FROM empdata WHERE Id = %s"
            self.cursor.execute(query, (emp_id,))
            current_info = self.cursor.fetchone()
            
            print(f"\nCurrent Information for Employee ID: {emp_id}")
            print(f"Name: {current_info[0]}")
            print(f"Email: {current_info[1]}")
            print(f"Phone: {current_info[2]}")
            print(f"Address: {current_info[3]}")
            print("\n" + "="*50)
            
        except Error as e:
            print(f"Error fetching employee details: {e}")
            input("\nPress Enter to continue...")
            self.menu()
            return
        
        # Get updated information
        print("Enter new information (press Enter to keep current value):")
        
        while True:
            email = input(f"Email [{current_info[1]}]: ").strip()
            if not email:
                email = current_info[1]
                break
            if self.validate_email(email):
                break
            print("Invalid email format!")
        
        while True:
            phone = input(f"Phone [{current_info[2]}]: ").strip()
            if not phone:
                phone = current_info[2]
                break
            if self.validate_phone(phone):
                break
            print("Invalid phone number!")
        
        address = input(f"Address [{current_info[3]}]: ").strip() or current_info[3]
        
        try:
            query = '''UPDATE empdata 
                      SET Email_Id = %s, Phone_no = %s, Address = %s 
                      WHERE Id = %s'''
            
            self.cursor.execute(query, (email, phone, address, emp_id))
            self.connection.commit()
            
            print(f"\n✓ Employee record updated successfully!")
            
        except Error as e:
            print(f"Error updating employee: {e}")
        
        input("\nPress Enter to continue...")
        self.menu()
    
    def promote_employee(self):
        """Promote employee (increase salary)"""
        self.clear_screen()
        print("{:>60}".format("-->> Promote Employee <<--\n"))
        
        emp_id = input("Enter Employee ID: ").strip()
        
        if not self.check_employee_exists(employee_id=emp_id):
            print("Employee record not found!")
            input("\nPress Enter to continue...")
            self.menu()
            return
        
        try:
            # Get current salary
            query = "SELECT Name, Salary FROM empdata WHERE Id = %s"
            self.cursor.execute(query, (emp_id,))
            result = self.cursor.fetchone()
            current_salary = result[1]
            
            print(f"\nEmployee: {result[0]}")
            print(f"Current Salary: ₹{current_salary:,.2f}")
            
            while True:
                try:
                    increase = float(input("\nEnter salary increase amount: ₹"))
                    if increase <= 0:
                        print("Increase amount must be greater than 0!")
                        continue
                    break
                except ValueError:
                    print("Please enter a valid number!")
            
            new_salary = current_salary + increase
            
            # Update salary
            query = "UPDATE empdata SET Salary = %s WHERE Id = %s"
            self.cursor.execute(query, (new_salary, emp_id))
            self.connection.commit()
            
            print(f"\n✓ Employee promoted successfully!")
            print(f"  New Salary: ₹{new_salary:,.2f}")
            print(f"  Increase: ₹{increase:,.2f}")
            
        except Error as e:
            print(f"Error promoting employee: {e}")
        
        input("\nPress Enter to continue...")
        self.menu()
    
    def remove_employee(self):
        """Remove employee record"""
        self.clear_screen()
        print("{:>60}".format("-->> Remove Employee Record <<--\n"))
        
        emp_id = input("Enter Employee ID to remove: ").strip()
        
        if not self.check_employee_exists(employee_id=emp_id):
            print("Employee record not found!")
            input("\nPress Enter to continue...")
            self.menu()
            return
        
        try:
            # Get employee name before deletion
            query = "SELECT Name FROM empdata WHERE Id = %s"
            self.cursor.execute(query, (emp_id,))
            emp_name = self.cursor.fetchone()[0]
            
            # Confirm deletion
            confirm = input(f"\nAre you sure you want to remove {emp_name} (ID: {emp_id})? [y/N]: ").lower()
            
            if confirm == 'y':
                query = "DELETE FROM empdata WHERE Id = %s"
                self.cursor.execute(query, (emp_id,))
                self.connection.commit()
                print(f"\n✓ Employee '{emp_name}' removed successfully!")
            else:
                print("Deletion cancelled.")
                
        except Error as e:
            print(f"Error removing employee: {e}")
        
        input("\nPress Enter to continue...")
        self.menu()
    
    def search_employee(self):
        """Search for employee by ID"""
        self.clear_screen()
        print("{:>60}".format("-->> Search Employee <<--\n"))
        
        emp_id = input("Enter Employee ID to search: ").strip()
        
        try:
            query = '''SELECT Id, Name, Email_Id, Phone_no, Address, Post, 
                      Salary, Joining_Date FROM empdata WHERE Id = %s'''
            
            self.cursor.execute(query, (emp_id,))
            employee = self.cursor.fetchone()
            
            if not employee:
                print("Employee record not found!")
            else:
                print("\n" + "="*60)
                print(f"EMPLOYEE DETAILS")
                print("="*60)
                print(f"ID           : {employee[0]}")
                print(f"Name         : {employee[1]}")
                print(f"Email        : {employee[2]}")
                print(f"Phone        : {employee[3]}")
                print(f"Address      : {employee[4]}")
                print(f"Post         : {employee[5]}")
                print(f"Salary       : ₹{employee[6]:,.2f}")
                print(f"Joining Date : {employee[7]}")
                print("="*60)
                
        except Error as e:
            print(f"Error searching employee: {e}")
        
        input("\nPress Enter to continue...")
        self.menu()
    
    def display_menu(self):
        """Display main menu"""
        self.clear_screen()
        print("{:>60}".format("╔═══════════════════════════════════════╗"))
        print("{:>60}".format("║     EMPLOYEE MANAGEMENT SYSTEM        ║"))
        print("{:>60}".format("╚═══════════════════════════════════════╝"))
        print("\n" + "="*60)
        print("MAIN MENU")
        print("="*60)
        print("1. Add New Employee")
        print("2. Display All Employees")
        print("3. Update Employee Details")
        print("4. Promote Employee (Increase Salary)")
        print("5. Remove Employee")
        print("6. Search Employee by ID")
        print("7. Switch to GUI Version")
        print("8. Exit")
        print("="*60)
    
    def menu(self):
        """Main menu handler"""
        self.display_menu()
        
        try:
            choice = input("\nEnter your choice [1-8]: ").strip()
            
            if choice == '1':
                self.add_employee()
            elif choice == '2':
                self.display_employees()
            elif choice == '3':
                self.update_employee()
            elif choice == '4':
                self.promote_employee()
            elif choice == '5':
                self.remove_employee()
            elif choice == '6':
                self.search_employee()
            elif choice == '7':
                print("\nSwitching to GUI Version...")
                self.cursor.close()
                self.connection.close()
                # Start GUI version
                launch_gui()
            elif choice == '8':
                print("\nThank you for using Employee Management System!")
                print("Have a nice day! :)")
                self.cursor.close()
                self.connection.close()
                sys.exit(0)
            else:
                print("Invalid choice! Please enter a number between 1 and 8.")
                input("\nPress Enter to continue...")
                self.menu()
                
        except KeyboardInterrupt:
            print("\n\nProgram interrupted by user.")
            self.cursor.close()
            self.connection.close()
            sys.exit(0)
        except Exception as e:
            print(f"An error occurred: {e}")
            input("\nPress Enter to continue...")
            self.menu()


class EmployeeManagementSystemGUI:
    """GUI Version"""
    def __init__(self, root):
        self.root = root
        self.root.title("Employee Management System")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f0f0f0')
        
        # Database connection
        self.connection = None
        self.cursor = None
        self.connect_db()
        
        # Regex patterns
        self.email_regex = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        self.phone_pattern = re.compile(r'^(?:(?:\+|0{0,2})91(\s*[\-]\s*)?|[0]?)?[789]\d{9}$')
        
        # Initialize status_bar as None
        self.status_bar = None
        
        self.setup_ui()
        
    def connect_db(self):
        """Establish database connection"""
        try:
            self.connection = mysql.connector.connect(
                host=config.DB_CONFIG['host'],
                user=config.DB_CONFIG['user'],
                password=config.DB_CONFIG['password'],
                database=config.DB_CONFIG['database'],
                autocommit=True
            )
            self.cursor = self.connection.cursor(buffered=True)
        except Error as e:
            messagebox.showerror("Database Error", f"Error connecting to MySQL: {e}")
            self.root.destroy()
    
    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_label = tk.Label(main_frame, text="Employee Management System", 
                               font=("Arial", 24, "bold"), bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=(0, 20))
        
        # Create notebook for tabs
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs
        self.create_add_tab(notebook)
        self.create_view_tab(notebook)
        self.create_update_tab(notebook)
        self.create_search_tab(notebook)
        
        # Status bar
        self.status_bar = tk.Label(self.root, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Load employees
        self.load_employees()
    
    def create_add_tab(self, notebook):
        """Create Add Employee tab"""
        add_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(add_frame, text="Add Employee")
        
        # Form fields
        fields_frame = tk.Frame(add_frame, bg='#f0f0f0')
        fields_frame.pack(pady=20)
        
        labels = ["Employee ID:", "Name:", "Email:", "Phone:", "Address:", "Post:", "Salary:"]
        self.add_entries = {}
        
        for i, label in enumerate(labels):
            tk.Label(fields_frame, text=label, bg='#f0f0f0', font=("Arial", 11)).grid(row=i, column=0, sticky='w', pady=5, padx=10)
            
            if label == "Address:":
                entry = tk.Text(fields_frame, height=4, width=30, font=("Arial", 10))
                entry.grid(row=i, column=1, pady=5, padx=10)
            else:
                entry = tk.Entry(fields_frame, width=35, font=("Arial", 10))
                entry.grid(row=i, column=1, pady=5, padx=10)
            
            self.add_entries[label[:-1].lower().replace(" ", "_")] = entry
        
        # Buttons
        button_frame = tk.Frame(add_frame, bg='#f0f0f0')
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Add Employee", command=self.add_employee, 
                 bg='#27ae60', fg='white', font=("Arial", 11, "bold"), 
                 padx=20, pady=5).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Clear", command=self.clear_add_form, 
                 bg='#e74c3c', fg='white', font=("Arial", 11, "bold"), 
                 padx=20, pady=5).pack(side=tk.LEFT, padx=10)
    
    def create_view_tab(self, notebook):
        """Create View Employees tab"""
        view_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(view_frame, text="View Employees")
        
        # Treeview for displaying employees
        columns = ("ID", "Name", "Email", "Phone", "Post", "Salary", "Joining Date")
        self.tree = ttk.Treeview(view_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(view_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Buttons
        button_frame = tk.Frame(view_frame, bg='#f0f0f0')
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Refresh", command=self.load_employees, 
                 bg='#3498db', fg='white', font=("Arial", 10, "bold"), 
                 padx=15, pady=3).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Delete Selected", command=self.delete_selected, 
                 bg='#e74c3c', fg='white', font=("Arial", 10, "bold"), 
                 padx=15, pady=3).pack(side=tk.LEFT, padx=5)
    
    def create_update_tab(self, notebook):
        """Create Update Employee tab"""
        update_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(update_frame, text="Update Employee")
        
        # Search section
        search_frame = tk.LabelFrame(update_frame, text="Search Employee", bg='#f0f0f0', font=("Arial", 11, "bold"))
        search_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(search_frame, text="Employee ID:", bg='#f0f0f0').pack(side=tk.LEFT, padx=10)
        self.search_id_entry = tk.Entry(search_frame, width=20)
        self.search_id_entry.pack(side=tk.LEFT, padx=10)
        
        tk.Button(search_frame, text="Search", command=self.search_for_update, 
                 bg='#3498db', fg='white').pack(side=tk.LEFT, padx=10)
        
        # Update form
        form_frame = tk.Frame(update_frame, bg='#f0f0f0')
        form_frame.pack(pady=20)
        
        update_labels = ["Email:", "Phone:", "Address:", "Post:", "Salary:"]
        self.update_entries = {}
        
        for i, label in enumerate(update_labels):
            tk.Label(form_frame, text=label, bg='#f0f0f0').grid(row=i, column=0, sticky='w', pady=5, padx=10)
            
            if label == "Address:":
                entry = tk.Text(form_frame, height=3, width=30)
                entry.grid(row=i, column=1, pady=5, padx=10)
            else:
                entry = tk.Entry(form_frame, width=30)
                entry.grid(row=i, column=1, pady=5, padx=10)
            
            self.update_entries[label[:-1].lower()] = entry
        
        # Update button
        tk.Button(update_frame, text="Update Employee", command=self.update_employee, 
                 bg='#f39c12', fg='white', font=("Arial", 11, "bold"), 
                 padx=20, pady=5).pack(pady=10)
    
    def create_search_tab(self, notebook):
        """Create Search Employee tab"""
        search_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(search_frame, text="Search")
        
        # Search by ID
        id_frame = tk.Frame(search_frame, bg='#f0f0f0')
        id_frame.pack(pady=20)
        
        tk.Label(id_frame, text="Search by Employee ID:", bg='#f0f0f0', font=("Arial", 11)).pack()
        self.search_entry = tk.Entry(id_frame, width=30, font=("Arial", 11))
        self.search_entry.pack(pady=5)
        
        tk.Button(id_frame, text="Search", command=self.search_employee, 
                 bg='#9b59b6', fg='white', font=("Arial", 11, "bold"), 
                 padx=20, pady=5).pack(pady=10)
        
        # Results display
        result_frame = tk.LabelFrame(search_frame, text="Employee Details", bg='#f0f0f0', font=("Arial", 11, "bold"))
        result_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.result_text = scrolledtext.ScrolledText(result_frame, height=10, width=50, font=("Arial", 10))
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def add_employee(self):
        """Add new employee to database"""
        try:
            # Get values from entries
            emp_id = self.add_entries['employee_id'].get().strip()
            name = self.add_entries['name'].get().strip()
            email = self.add_entries['email'].get().strip()
            phone = self.add_entries['phone'].get().strip()
            address = self.add_entries['address'].get("1.0", tk.END).strip()
            post = self.add_entries['post'].get().strip()
            salary = self.add_entries['salary'].get().strip()
            
            # Validation
            if not all([emp_id, name, email, phone, post, salary]):
                messagebox.showwarning("Validation Error", "All fields are required!")
                return
            
            if not re.fullmatch(self.email_regex, email):
                messagebox.showwarning("Validation Error", "Invalid email format!")
                return
            
            if not self.phone_pattern.match(phone):
                messagebox.showwarning("Validation Error", "Invalid phone number!")
                return
            
            try:
                salary = float(salary)
                if salary <= 0:
                    messagebox.showwarning("Validation Error", "Salary must be greater than 0!")
                    return
            except ValueError:
                messagebox.showwarning("Validation Error", "Invalid salary amount!")
                return
            
            # Check if employee ID already exists
            self.cursor.execute("SELECT COUNT(*) FROM empdata WHERE Id = %s", (emp_id,))
            if self.cursor.fetchone()[0] > 0:
                messagebox.showwarning("Duplicate ID", "Employee ID already exists!")
                return
            
            # Insert into database
            joining_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            query = '''INSERT INTO empdata (Id, Name, Email_Id, Phone_no, Address, Post, Salary, Joining_Date) 
                      VALUES (%s, %s, %s, %s, %s, %s, %s, %s)'''
            
            self.cursor.execute(query, (emp_id, name, email, phone, address, post, salary, joining_date))
            self.connection.commit()
            
            messagebox.showinfo("Success", f"Employee '{name}' added successfully!")
            self.clear_add_form()
            self.load_employees()
            self.status_bar.config(text=f"Employee '{name}' added successfully")
            
        except Error as e:
            messagebox.showerror("Database Error", f"Error adding employee: {e}")
    
    def clear_add_form(self):
        """Clear all fields in add form"""
        for entry in self.add_entries.values():
            if isinstance(entry, tk.Text):
                entry.delete("1.0", tk.END)
            else:
                entry.delete(0, tk.END)
        self.status_bar.config(text="Form cleared")
    
    def load_employees(self):
        """Load all employees into treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            query = '''SELECT Id, Name, Email_Id, Phone_no, Post, Salary, 
                      DATE(Joining_Date) FROM empdata ORDER BY Joining_Date DESC'''
            
            self.cursor.execute(query)
            employees = self.cursor.fetchall()
            
            for emp in employees:
                self.tree.insert("", tk.END, values=emp)
            
            self.status_bar.config(text=f"Loaded {len(employees)} employees")
            
        except Error as e:
            messagebox.showerror("Database Error", f"Error loading employees: {e}")
    
    def delete_selected(self):
        """Delete selected employee"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select an employee to delete")
            return
        
        # Get employee details
        item = self.tree.item(selected_item[0])
        emp_id, emp_name = item['values'][0], item['values'][1]
        
        # Confirm deletion
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete {emp_name} (ID: {emp_id})?"):
            try:
                self.cursor.execute("DELETE FROM empdata WHERE Id = %s", (emp_id,))
                self.connection.commit()
                
                self.tree.delete(selected_item[0])
                messagebox.showinfo("Success", f"Employee '{emp_name}' deleted successfully!")
                self.status_bar.config(text=f"Employee '{emp_name}' deleted")
                
            except Error as e:
                messagebox.showerror("Database Error", f"Error deleting employee: {e}")
    
    def search_for_update(self):
        """Search employee for updating"""
        emp_id = self.search_id_entry.get().strip()
        if not emp_id:
            messagebox.showwarning("Input Error", "Please enter Employee ID")
            return
        
        try:
            query = "SELECT Email_Id, Phone_no, Address, Post, Salary FROM empdata WHERE Id = %s"
            self.cursor.execute(query, (emp_id,))
            result = self.cursor.fetchone()
            
            if result:
                # Populate update form
                fields = ['email', 'phone', 'address', 'post', 'salary']
                for field, value in zip(fields, result):
                    if field == 'address':
                        self.update_entries[field].delete("1.0", tk.END)
                        self.update_entries[field].insert("1.0", value)
                    else:
                        self.update_entries[field].delete(0, tk.END)
                        self.update_entries[field].insert(0, str(value))
                
                self.status_bar.config(text=f"Employee ID {emp_id} loaded for update")
            else:
                messagebox.showinfo("Not Found", f"No employee found with ID: {emp_id}")
                
        except Error as e:
            messagebox.showerror("Database Error", f"Error searching employee: {e}")
    
    def update_employee(self):
        """Update employee details"""
        emp_id = self.search_id_entry.get().strip()
        if not emp_id:
            messagebox.showwarning("Input Error", "Please search for an employee first")
            return
        
        try:
            # Get updated values
            email = self.update_entries['email'].get().strip()
            phone = self.update_entries['phone'].get().strip()
            address = self.update_entries['address'].get("1.0", tk.END).strip()
            post = self.update_entries['post'].get().strip()
            salary = self.update_entries['salary'].get().strip()
            
            # Validation
            if not re.fullmatch(self.email_regex, email):
                messagebox.showwarning("Validation Error", "Invalid email format!")
                return
            
            if not self.phone_pattern.match(phone):
                messagebox.showwarning("Validation Error", "Invalid phone number!")
                return
            
            try:
                salary = float(salary)
                if salary <= 0:
                    messagebox.showwarning("Validation Error", "Salary must be greater than 0!")
                    return
            except ValueError:
                messagebox.showwarning("Validation Error", "Invalid salary amount!")
                return
            
            # Update database
            query = '''UPDATE empdata SET Email_Id = %s, Phone_no = %s, 
                      Address = %s, Post = %s, Salary = %s WHERE Id = %s'''
            
            self.cursor.execute(query, (email, phone, address, post, salary, emp_id))
            self.connection.commit()
            
            messagebox.showinfo("Success", f"Employee ID {emp_id} updated successfully!")
            self.status_bar.config(text=f"Employee ID {emp_id} updated")
            self.load_employees()
            
        except Error as e:
            messagebox.showerror("Database Error", f"Error updating employee: {e}")
    
    def search_employee(self):
        """Search employee by ID"""
        emp_id = self.search_entry.get().strip()
        if not emp_id:
            messagebox.showwarning("Input Error", "Please enter Employee ID")
            return
        
        try:
            query = '''SELECT Id, Name, Email_Id, Phone_no, Address, Post, 
                      Salary, Joining_Date FROM empdata WHERE Id = %s'''
            
            self.cursor.execute(query, (emp_id,))
            employee = self.cursor.fetchone()
            
            self.result_text.delete("1.0", tk.END)
            
            if employee:
                details = f"""Employee Details:
─────────────────────────────
ID           : {employee[0]}
Name         : {employee[1]}
Email        : {employee[2]}
Phone        : {employee[3]}
Address      : {employee[4]}
Post         : {employee[5]}
Salary       : ₹{employee[6]:,.2f}
Joining Date : {employee[7]}
─────────────────────────────"""
                self.result_text.insert("1.0", details)
                self.status_bar.config(text=f"Employee ID {emp_id} found")
            else:
                self.result_text.insert("1.0", f"No employee found with ID: {emp_id}")
                self.status_bar.config(text=f"Employee ID {emp_id} not found")
                
        except Error as e:
            messagebox.showerror("Database Error", f"Error searching employee: {e}")


def create_database():
    """Create database and table if they don't exist"""
    try:
        connection = mysql.connector.connect(
            host=config.DB_CONFIG['host'],
            user=config.DB_CONFIG['user'],
            password=config.DB_CONFIG['password']
        )
        cursor = connection.cursor()
        
        cursor.execute("CREATE DATABASE IF NOT EXISTS EmployeeManagementSystem")
        cursor.execute("USE EmployeeManagementSystem")
        
        create_table_query = """
        CREATE TABLE IF NOT EXISTS empdata (
            Id VARCHAR(20) PRIMARY KEY,
            Name VARCHAR(100) NOT NULL,
            Email_Id VARCHAR(100) UNIQUE NOT NULL,
            Phone_no VARCHAR(15) UNIQUE NOT NULL,
            Address TEXT,
            Post VARCHAR(50),
            Salary DECIMAL(10, 2),
            Joining_Date DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
        cursor.execute(create_table_query)
        
        print("Database setup completed!")
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"Error setting up database: {e}")
        return False
    return True


def launch_gui():
    """Launch the GUI version"""
    root = tk.Tk()
    app = EmployeeManagementSystemGUI(root)
    root.mainloop()


def main():
    """Main entry point"""
    print("=" * 60)
    print("EMPLOYEE MANAGEMENT SYSTEM")
    print("=" * 60)
    print("\nChoose interface type:")
    print("1. Command-line Interface")
    print("2. Graphical User Interface (GUI)")
    print("3. Exit")
    
    choice = input("\nEnter choice [1/2/3]: ").strip()
    
    # Create database first
    print("\nSetting up database...")
    if not create_database():
        print("Failed to setup database. Exiting...")
        return
    
    if choice == '1':
        print("\nStarting Command-line Interface...")
        system = EmployeeManagementSystem()
        system.menu()
    elif choice == '2':
        print("\nStarting Graphical Interface...")
        launch_gui()
    elif choice == '3':
        print("\nExiting...")
        sys.exit(0)
    else:
        print("Invalid choice!")
        main()


if __name__ == "__main__":
    main()