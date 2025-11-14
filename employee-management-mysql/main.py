from tkinter import *
from tkinter import messagebox, ttk, filedialog
from tkcalendar import DateEntry
from sqlClient import mySqlClient
import json
import csv
from datetime import datetime
import re

# Load configuration
try:
    with open('config.json', 'r') as file:
        configData = json.load(file)
except FileNotFoundError:
    messagebox.showerror("Error", "config.json file not found!")
    exit(1)

# Initialize SQL client
try:
    sqlClient = mySqlClient(
        username=configData['user'], 
        password=configData['pass'], 
        host=configData['host'], 
        database=configData['database']
    )
except Exception as e:
    messagebox.showerror("Database Error", f"Failed to connect to database:\n{str(e)}")
    exit(1)

# Create main window
window = Tk()
window.title("Employee Management System")

# Set window size and position
screenWidth = window.winfo_screenwidth()
screenHeight = window.winfo_screenheight()
windowWidth = int(screenWidth * 0.8)
windowHeight = int(screenHeight * 0.8)
x = (screenWidth - windowWidth) // 2
y = (screenHeight - windowHeight) // 2
window.geometry(f"{windowWidth}x{windowHeight}+{x}+{y}")

# Configure style
style = ttk.Style()
style.theme_use('clam')
style.configure('Title.TLabel', font=('Arial', 24, 'bold'), foreground='#2c3e50')
style.configure('Subtitle.TLabel', font=('Arial', 12), foreground='#34495e')
style.configure('Action.TButton', font=('Arial', 11), padding=10)
style.configure('Treeview.Heading', font=('Arial', 10, 'bold'))
style.configure('Treeview', font=('Arial', 10), rowheight=25)

# Colors
BG_COLOR = '#ecf0f1'
BUTTON_COLOR = '#3498db'
BUTTON_HOVER = '#2980b9'
SUCCESS_COLOR = '#27ae60'
DANGER_COLOR = '#e74c3c'

window.configure(bg=BG_COLOR)

# Validation functions
def validate_name(name):
    """Validate name contains only letters and spaces."""
    return bool(re.match(r'^[a-zA-Z\s]+$', name))

def validate_salary(salary):
    """Validate salary is a positive number."""
    try:
        return float(salary) > 0
    except ValueError:
        return False

def validate_date(date_str):
    """Validate date format."""
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False

def clear_window():
    """Clear all widgets from window."""
    for widget in window.winfo_children():
        widget.destroy()

def create_menu_button(parent, text, command, row):
    """Create a styled menu button."""
    btn = Button(
        parent, 
        text=text,
        command=command,
        font=('Arial', 12, 'bold'),
        bg=BUTTON_COLOR,
        fg='white',
        activebackground=BUTTON_HOVER,
        activeforeground='white',
        bd=0,
        padx=30,
        pady=15,
        cursor='hand2',
        width=25
    )
    btn.grid(row=row, column=0, pady=10, padx=20)
    return btn

def homeScreen():
    """Display home screen with main options."""
    clear_window()
    
    # Main frame
    frame = Frame(window, bg=BG_COLOR)
    frame.pack(expand=True)
    
    # Title
    title = Label(
        frame, 
        text="Employee Management System",
        font=('Arial', 28, 'bold'),
        fg='#2c3e50',
        bg=BG_COLOR
    )
    title.grid(row=0, column=0, pady=(0, 10))
    
    subtitle = Label(
        frame,
        text="Manage your workforce efficiently",
        font=('Arial', 12),
        fg='#7f8c8d',
        bg=BG_COLOR
    )
    subtitle.grid(row=1, column=0, pady=(0, 30))
    
    # Options frame
    optionsFrame = LabelFrame(
        frame, 
        text="Main Menu",
        font=('Arial', 14, 'bold'),
        bg=BG_COLOR,
        fg='#2c3e50',
        bd=2,
        relief=GROOVE
    )
    optionsFrame.grid(row=2, column=0, padx=20, pady=10)
    
    # Menu buttons
    create_menu_button(optionsFrame, '➕ Add New Employee', addScreen, 0)
    create_menu_button(optionsFrame, '🗑️ Delete Employee', deleteScreen, 1)
    create_menu_button(optionsFrame, '✏️ Update Employee', updateScreen, 2)
    create_menu_button(optionsFrame, '👥 View All Employees', allEmployeeScreen, 3)
    create_menu_button(optionsFrame, '🔍 Search Employees', searchScreen, 4)
    create_menu_button(optionsFrame, '📊 Export to CSV', exportToCSV, 5)
    
    # Exit button
    exitBtn = Button(
        optionsFrame,
        text='Exit',
        command=window.quit,
        font=('Arial', 11),
        bg=DANGER_COLOR,
        fg='white',
        activebackground='#c0392b',
        activeforeground='white',
        bd=0,
        padx=30,
        pady=10,
        cursor='hand2',
        width=25
    )
    exitBtn.grid(row=6, column=0, pady=15, padx=20)

def addScreen():
    """Screen to add a new employee."""
    clear_window()
    
    def saveEmployee():
        firstname = firstNameEntry.get().strip()
        lastname = lastNameEntry.get().strip()
        birthDate = birthDateEntry.get_date().strftime('%Y-%m-%d')
        joiningDate = joiningDateEntry.get_date().strftime('%Y-%m-%d')
        salary = salaryEntry.get().strip()
        department = departmentCombo.get().strip()
        
        # Validation
        if not all([firstname, lastname, salary, department]):
            messagebox.showerror("Error", "All fields are required!")
            return
        
        if not validate_name(firstname) or not validate_name(lastname):
            messagebox.showerror("Error", "Names should contain only letters and spaces!")
            return
        
        if not validate_salary(salary):
            messagebox.showerror("Error", "Salary must be a positive number!")
            return
        
        # Check birth date is before joining date
        if birthDate >= joiningDate:
            messagebox.showerror("Error", "Birth date must be before joining date!")
            return
        
        try:
            sqlClient.insertEmployee(
                name=f'{firstname.capitalize()} {lastname.capitalize()}',
                dateOfBirth=birthDate,
                joiningDate=joiningDate,
                salary=float(salary),
                department=department
            )
            messagebox.showinfo("Success", "Employee added successfully!")
            
            # Clear fields
            firstNameEntry.delete(0, END)
            lastNameEntry.delete(0, END)
            salaryEntry.delete(0, END)
            departmentCombo.set('')
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add employee:\n{str(e)}")
    
    frame = Frame(window, bg=BG_COLOR)
    frame.pack(expand=True)
    
    # Title
    title = Label(
        frame,
        text="Add New Employee",
        font=('Arial', 20, 'bold'),
        fg='#2c3e50',
        bg=BG_COLOR
    )
    title.grid(row=0, column=0, columnspan=2, pady=20)
    
    # Employee details frame
    detailsFrame = LabelFrame(
        frame,
        text="Employee Information",
        font=('Arial', 12, 'bold'),
        bg=BG_COLOR,
        fg='#2c3e50',
        bd=2,
        relief=GROOVE,
        padx=20,
        pady=20
    )
    detailsFrame.grid(row=1, column=0, padx=40, pady=10)
    
    # Labels and entries
    labels = ["First Name:", "Last Name:", "Birth Date:", "Joining Date:", "Salary:", "Department:"]
    
    for i, label_text in enumerate(labels):
        label = Label(detailsFrame, text=label_text, font=('Arial', 11), bg=BG_COLOR, fg='#34495e')
        label.grid(row=i, column=0, sticky=W, pady=8, padx=(0, 10))
    
    firstNameEntry = Entry(detailsFrame, font=('Arial', 11), width=30, bd=2, relief=SOLID)
    firstNameEntry.grid(row=0, column=1, pady=8)
    
    lastNameEntry = Entry(detailsFrame, font=('Arial', 11), width=30, bd=2, relief=SOLID)
    lastNameEntry.grid(row=1, column=1, pady=8)
    
    birthDateEntry = DateEntry(detailsFrame, font=('Arial', 11), width=28, bd=2, date_pattern='yyyy-mm-dd')
    birthDateEntry.grid(row=2, column=1, pady=8)
    
    joiningDateEntry = DateEntry(detailsFrame, font=('Arial', 11), width=28, bd=2, date_pattern='yyyy-mm-dd')
    joiningDateEntry.grid(row=3, column=1, pady=8)
    
    salaryEntry = Entry(detailsFrame, font=('Arial', 11), width=30, bd=2, relief=SOLID)
    salaryEntry.grid(row=4, column=1, pady=8)
    
    departments = ['IT', 'HR', 'Finance', 'Marketing', 'Operations', 'Sales', 'Engineering', 'Other']
    departmentCombo = ttk.Combobox(detailsFrame, values=departments, font=('Arial', 11), width=28, state='normal')
    departmentCombo.grid(row=5, column=1, pady=8)
    
    # Buttons frame
    btnFrame = Frame(frame, bg=BG_COLOR)
    btnFrame.grid(row=2, column=0, pady=20)
    
    saveBtn = Button(
        btnFrame,
        text="💾 Save Employee",
        command=saveEmployee,
        font=('Arial', 12, 'bold'),
        bg=SUCCESS_COLOR,
        fg='white',
        activebackground='#229954',
        bd=0,
        padx=20,
        pady=10,
        cursor='hand2',
        width=20
    )
    saveBtn.grid(row=0, column=0, padx=10)
    
    cancelBtn = Button(
        btnFrame,
        text="← Back",
        command=homeScreen,
        font=('Arial', 12),
        bg='#95a5a6',
        fg='white',
        activebackground='#7f8c8d',
        bd=0,
        padx=20,
        pady=10,
        cursor='hand2',
        width=20
    )
    cancelBtn.grid(row=0, column=1, padx=10)

def deleteScreen():
    """Screen to delete an employee."""
    clear_window()
    
    frame = Frame(window, bg=BG_COLOR)
    frame.pack(expand=True)
    
    title = Label(
        frame,
        text="Delete Employee",
        font=('Arial', 20, 'bold'),
        fg='#2c3e50',
        bg=BG_COLOR
    )
    title.grid(row=0, column=0, pady=20)
    
    findFrame = LabelFrame(
        frame,
        text="Search Employee to Delete",
        font=('Arial', 12, 'bold'),
        bg=BG_COLOR,
        fg='#2c3e50',
        bd=2,
        relief=GROOVE,
        padx=20,
        pady=20
    )
    findFrame.grid(row=1, column=0, padx=20, pady=10)
    
    options = ["Id", "Name", "Birth Date", "Joining Date", "Salary"]
    usingOpt = StringVar(findFrame)
    usingOpt.set("Id")
    
    Label(findFrame, text="Search by:", font=('Arial', 11), bg=BG_COLOR).grid(row=0, column=0, sticky=W, pady=5)
    menu = ttk.Combobox(findFrame, textvariable=usingOpt, values=options, font=('Arial', 11), width=25, state='readonly')
    menu.grid(row=0, column=1, padx=10, pady=5)
    
    Label(findFrame, text="Search value:", font=('Arial', 11), bg=BG_COLOR).grid(row=1, column=0, sticky=W, pady=5)
    valueEntry = Entry(findFrame, font=('Arial', 11), width=28, bd=2, relief=SOLID)
    valueEntry.grid(row=1, column=1, padx=10, pady=5)
    
    # Results frame
    resultsFrame = Frame(frame, bg=BG_COLOR)
    resultsFrame.grid(row=2, column=0, pady=20)
    
    def searchAndDelete():
        for widget in resultsFrame.winfo_children():
            widget.destroy()
        
        search_method = usingOpt.get()
        search_value = valueEntry.get().strip()
        
        if not search_value:
            messagebox.showerror("Error", "Please enter a search value!")
            return
        
        try:
            employees = sqlClient.findEmployee(method=search_method, value=search_value)
            
            if not employees:
                messagebox.showinfo("No Results", "No employees found matching your search.")
                return
            
            # Create treeview
            tree = ttk.Treeview(
                resultsFrame,
                columns=("ID", "Name", "DOB", "Join Date", "Salary", "Department"),
                show='headings',
                height=10
            )
            
            # Configure columns
            tree.heading("ID", text="ID")
            tree.heading("Name", text="Name")
            tree.heading("DOB", text="Date of Birth")
            tree.heading("Join Date", text="Joining Date")
            tree.heading("Salary", text="Salary")
            tree.heading("Department", text="Department")
            
            tree.column("ID", width=50, anchor=CENTER)
            tree.column("Name", width=200, anchor=W)
            tree.column("DOB", width=100, anchor=CENTER)
            tree.column("Join Date", width=100, anchor=CENTER)
            tree.column("Salary", width=100, anchor=CENTER)
            tree.column("Department", width=150, anchor=W)
            
            for row in employees:
                tree.insert("", "end", values=row)
            
            tree.grid(row=0, column=0, columnspan=2, pady=10)
            
            # Scrollbar
            scrollbar = ttk.Scrollbar(resultsFrame, orient=VERTICAL, command=tree.yview)
            scrollbar.grid(row=0, column=2, sticky=NS)
            tree.configure(yscrollcommand=scrollbar.set)
            
            def deleteSelected():
                selected = tree.selection()
                if not selected:
                    messagebox.showerror("Error", "Please select an employee to delete!")
                    return
                
                item_values = tree.item(selected[0], 'values')
                employee_name = item_values[1]
                
                result = messagebox.askyesno(
                    "Confirm Delete",
                    f"Are you sure you want to delete {employee_name}?\nThis action cannot be undone!"
                )
                
                if result:
                    try:
                        sqlClient.deleteEmployee(method=search_method, value=item_values[0])
                        messagebox.showinfo("Success", "Employee deleted successfully!")
                        deleteScreen()
                    except Exception as e:
                        messagebox.showerror("Error", f"Failed to delete employee:\n{str(e)}")
            
            deleteBtn = Button(
                resultsFrame,
                text="🗑️ Delete Selected",
                command=deleteSelected,
                font=('Arial', 11, 'bold'),
                bg=DANGER_COLOR,
                fg='white',
                bd=0,
                padx=20,
                pady=8,
                cursor='hand2'
            )
            deleteBtn.grid(row=1, column=0, pady=10, padx=5)
            
        except Exception as e:
            messagebox.showerror("Error", f"Search failed:\n{str(e)}")
    
    searchBtn = Button(
        findFrame,
        text="🔍 Search",
        command=searchAndDelete,
        font=('Arial', 11),
        bg=BUTTON_COLOR,
        fg='white',
        bd=0,
        padx=15,
        pady=8,
        cursor='hand2'
    )
    searchBtn.grid(row=2, column=0, columnspan=2, pady=10)
    
    backBtn = Button(
        frame,
        text="← Back to Home",
        command=homeScreen,
        font=('Arial', 11),
        bg='#95a5a6',
        fg='white',
        bd=0,
        padx=20,
        pady=10,
        cursor='hand2'
    )
    backBtn.grid(row=3, column=0, pady=10)

def updateScreen():
    """Screen to update an employee."""
    clear_window()
    
    frame = Frame(window, bg=BG_COLOR)
    frame.pack(expand=True)
    
    title = Label(
        frame,
        text="Update Employee",
        font=('Arial', 20, 'bold'),
        fg='#2c3e50',
        bg=BG_COLOR
    )
    title.grid(row=0, column=0, pady=20)
    
    findFrame = LabelFrame(
        frame,
        text="Search Employee to Update",
        font=('Arial', 12, 'bold'),
        bg=BG_COLOR,
        fg='#2c3e50',
        bd=2,
        relief=GROOVE,
        padx=20,
        pady=20
    )
    findFrame.grid(row=1, column=0, padx=20, pady=10)
    
    options = ["Id", "Name", "Birth Date", "Joining Date", "Salary"]
    usingOpt = StringVar(findFrame)
    usingOpt.set("Id")
    
    Label(findFrame, text="Search by:", font=('Arial', 11), bg=BG_COLOR).grid(row=0, column=0, sticky=W, pady=5)
    menu = ttk.Combobox(findFrame, textvariable=usingOpt, values=options, font=('Arial', 11), width=25, state='readonly')
    menu.grid(row=0, column=1, padx=10, pady=5)
    
    Label(findFrame, text="Search value:", font=('Arial', 11), bg=BG_COLOR).grid(row=1, column=0, sticky=W, pady=5)
    valueEntry = Entry(findFrame, font=('Arial', 11), width=28, bd=2, relief=SOLID)
    valueEntry.grid(row=1, column=1, padx=10, pady=5)
    
    resultsFrame = Frame(frame, bg=BG_COLOR)
    resultsFrame.grid(row=2, column=0, pady=20)
    
    def searchAndUpdate():
        for widget in resultsFrame.winfo_children():
            widget.destroy()
        
        search_method = usingOpt.get()
        search_value = valueEntry.get().strip()
        
        if not search_value:
            messagebox.showerror("Error", "Please enter a search value!")
            return
        
        try:
            employees = sqlClient.findEmployee(method=search_method, value=search_value)
            
            if not employees:
                messagebox.showinfo("No Results", "No employees found matching your search.")
                return
            
            tree = ttk.Treeview(
                resultsFrame,
                columns=("ID", "Name", "DOB", "Join Date", "Salary", "Department"),
                show='headings',
                height=10
            )
            
            tree.heading("ID", text="ID")
            tree.heading("Name", text="Name")
            tree.heading("DOB", text="Date of Birth")
            tree.heading("Join Date", text="Joining Date")
            tree.heading("Salary", text="Salary")
            tree.heading("Department", text="Department")
            
            tree.column("ID", width=50, anchor=CENTER)
            tree.column("Name", width=200, anchor=W)
            tree.column("DOB", width=100, anchor=CENTER)
            tree.column("Join Date", width=100, anchor=CENTER)
            tree.column("Salary", width=100, anchor=CENTER)
            tree.column("Department", width=150, anchor=W)
            
            for row in employees:
                tree.insert("", "end", values=row)
            
            tree.grid(row=0, column=0, columnspan=2, pady=10)
            
            scrollbar = ttk.Scrollbar(resultsFrame, orient=VERTICAL, command=tree.yview)
            scrollbar.grid(row=0, column=2, sticky=NS)
            tree.configure(yscrollcommand=scrollbar.set)
            
            def editSelected():
                selected = tree.selection()
                if not selected:
                    messagebox.showerror("Error", "Please select an employee to update!")
                    return
                
                item_values = tree.item(selected[0], 'values')
                showEditForm(item_values)
            
            updateBtn = Button(
                resultsFrame,
                text="✏️ Edit Selected",
                command=editSelected,
                font=('Arial', 11, 'bold'),
                bg=BUTTON_COLOR,
                fg='white',
                bd=0,
                padx=20,
                pady=8,
                cursor='hand2'
            )
            updateBtn.grid(row=1, column=0, pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Search failed:\n{str(e)}")
    
    searchBtn = Button(
        findFrame,
        text="🔍 Search",
        command=searchAndUpdate,
        font=('Arial', 11),
        bg=BUTTON_COLOR,
        fg='white',
        bd=0,
        padx=15,
        pady=8,
        cursor='hand2'
    )
    searchBtn.grid(row=2, column=0, columnspan=2, pady=10)
    
    backBtn = Button(
        frame,
        text="← Back to Home",
        command=homeScreen,
        font=('Arial', 11),
        bg='#95a5a6',
        fg='white',
        bd=0,
        padx=20,
        pady=10,
        cursor='hand2'
    )
    backBtn.grid(row=3, column=0, pady=10)

def showEditForm(employee_data):
    """Show form to edit employee details."""
    clear_window()
    
    def saveUpdates():
        firstname = firstNameEntry.get().strip()
        lastname = lastNameEntry.get().strip()
        birthDate = birthDateEntry.get_date().strftime('%Y-%m-%d')
        joiningDate = joiningDateEntry.get_date().strftime('%Y-%m-%d')
        salary = salaryEntry.get().strip()
        department = departmentCombo.get().strip()
        
        if not all([firstname, lastname, salary, department]):
            messagebox.showerror("Error", "All fields are required!")
            return
        
        if not validate_name(firstname) or not validate_name(lastname):
            messagebox.showerror("Error", "Names should contain only letters!")
            return
        
        if not validate_salary(salary):
            messagebox.showerror("Error", "Salary must be a positive number!")
            return
        
        try:
            new_values = (
                employee_data[0],  # ID
                f'{firstname.capitalize()} {lastname.capitalize()}',
                birthDate,
                joiningDate,
                float(salary),
                department
            )
            
            sqlClient.updateEmployee(method="Id", value=employee_data, newValue=new_values)
            messagebox.showinfo("Success", "Employee updated successfully!")
            updateScreen()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update employee:\n{str(e)}")
    
    frame = Frame(window, bg=BG_COLOR)
    frame.pack(expand=True)
    
    title = Label(
        frame,
        text="Edit Employee Details",
        font=('Arial', 20, 'bold'),
        fg='#2c3e50',
        bg=BG_COLOR
    )
    title.grid(row=0, column=0, columnspan=2, pady=20)
    
    detailsFrame = LabelFrame(
        frame,
        text=f"Editing: {employee_data[1]}",
        font=('Arial', 12, 'bold'),
        bg=BG_COLOR,
        fg='#2c3e50',
        bd=2,
        relief=GROOVE,
        padx=20,
        pady=20
    )
    detailsFrame.grid(row=1, column=0, padx=40, pady=10)
    
    labels = ["First Name:", "Last Name:", "Birth Date:", "Joining Date:", "Salary:", "Department:"]
    
    for i, label_text in enumerate(labels):
        label = Label(detailsFrame, text=label_text, font=('Arial', 11), bg=BG_COLOR, fg='#34495e')
        label.grid(row=i, column=0, sticky=W, pady=8, padx=(0, 10))
    
    # Pre-fill with existing data
    name_parts = employee_data[1].split(' ', 1)
    firstname_val = name_parts[0] if len(name_parts) > 0 else ''
    lastname_val = name_parts[1] if len(name_parts) > 1 else ''
    
    firstNameEntry = Entry(detailsFrame, font=('Arial', 11), width=30, bd=2, relief=SOLID)
    firstNameEntry.insert(0, firstname_val)
    firstNameEntry.grid(row=0, column=1, pady=8)
    
    lastNameEntry = Entry(detailsFrame, font=('Arial', 11), width=30, bd=2, relief=SOLID)
    lastNameEntry.insert(0, lastname_val)
    lastNameEntry.grid(row=1, column=1, pady=8)
    
    birthDateEntry = DateEntry(detailsFrame, font=('Arial', 11), width=28, bd=2, date_pattern='yyyy-mm-dd')
    birthDateEntry.set_date(employee_data[2])
    birthDateEntry.grid(row=2, column=1, pady=8)
    
    joiningDateEntry = DateEntry(detailsFrame, font=('Arial', 11), width=28, bd=2, date_pattern='yyyy-mm-dd')
    joiningDateEntry.set_date(employee_data[3])
    joiningDateEntry.grid(row=3, column=1, pady=8)
    
    salaryEntry = Entry(detailsFrame, font=('Arial', 11), width=30, bd=2, relief=SOLID)
    salaryEntry.insert(0, str(employee_data[4]))
    salaryEntry.grid(row=4, column=1, pady=8)
    
    departments = ['IT', 'HR', 'Finance', 'Marketing', 'Operations', 'Sales', 'Engineering', 'Other']
    departmentCombo = ttk.Combobox(detailsFrame, values=departments, font=('Arial', 11), width=28)
    departmentCombo.set(employee_data[5])
    departmentCombo.grid(row=5, column=1, pady=8)
    
    btnFrame = Frame(frame, bg=BG_COLOR)
    btnFrame.grid(row=2, column=0, pady=20)
    
    saveBtn = Button(
        btnFrame,
        text="💾 Save Changes",
        command=saveUpdates,
        font=('Arial', 12, 'bold'),
        bg=SUCCESS_COLOR,
        fg='white',
        bd=0,
        padx=20,
        pady=10,
        cursor='hand2',
        width=20
    )
    saveBtn.grid(row=0, column=0, padx=10)
    
    cancelBtn = Button(
        btnFrame,
        text="← Cancel",
        command=updateScreen,
        font=('Arial', 12),
        bg='#95a5a6',
        fg='white',
        bd=0,
        padx=20,
        pady=10,
        cursor='hand2',
        width=20
    )
    cancelBtn.grid(row=0, column=1, padx=10)

def allEmployeeScreen():
    """Display all employees."""
    try:
        employees = sqlClient.getAllEmployees()
        
        if not employees:
            messagebox.showinfo("No Data", "No employees found in the database.")
            return
        
        clear_window()
        
        frame = Frame(window, bg=BG_COLOR)
        frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        title = Label(
            frame,
            text=f"All Employees ({len(employees)} total)",
            font=('Arial', 20, 'bold'),
            fg='#2c3e50',
            bg=BG_COLOR
        )
        title.pack(pady=(0, 20))
        
        # Create frame for treeview and scrollbars
        treeFrame = Frame(frame, bg=BG_COLOR)
        treeFrame.pack(fill=BOTH, expand=True)
        
        # Create treeview
        tree = ttk.Treeview(
            treeFrame,
            columns=("ID", "Name", "DOB", "Join Date", "Salary", "Department"),
            show='headings',
            height=20
        )
        
        # Configure columns
        tree.heading("ID", text="ID")
        tree.heading("Name", text="Name")
        tree.heading("DOB", text="Date of Birth")
        tree.heading("Join Date", text="Joining Date")
        tree.heading("Salary", text="Salary")
        tree.heading("Department", text="Department")
        
        tree.column("ID", width=50, anchor=CENTER)
        tree.column("Name", width=250, anchor=W)
        tree.column("DOB", width=120, anchor=CENTER)
        tree.column("Join Date", width=120, anchor=CENTER)
        tree.column("Salary", width=120, anchor=CENTER)
        tree.column("Department", width=200, anchor=W)
        
        # Add data
        for row in employees:
            tree.insert("", "end", values=row)
        
        # Scrollbars
        vsb = ttk.Scrollbar(treeFrame, orient=VERTICAL, command=tree.yview)
        hsb = ttk.Scrollbar(treeFrame, orient=HORIZONTAL, command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # Grid layout
        tree.grid(row=0, column=0, sticky=NSEW)
        vsb.grid(row=0, column=1, sticky=NS)
        hsb.grid(row=1, column=0, sticky=EW)
        
        treeFrame.grid_rowconfigure(0, weight=1)
        treeFrame.grid_columnconfigure(0, weight=1)
        
        # Buttons
        btnFrame = Frame(frame, bg=BG_COLOR)
        btnFrame.pack(pady=20)
        
        backBtn = Button(
            btnFrame,
            text="← Back to Home",
            command=homeScreen,
            font=('Arial', 11),
            bg='#95a5a6',
            fg='white',
            bd=0,
            padx=20,
            pady=10,
            cursor='hand2'
        )
        backBtn.pack()
        
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load employees:\n{str(e)}")

def searchScreen():
    """Screen to search employees."""
    clear_window()
    
    frame = Frame(window, bg=BG_COLOR)
    frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
    
    title = Label(
        frame,
        text="Search Employees",
        font=('Arial', 20, 'bold'),
        fg='#2c3e50',
        bg=BG_COLOR
    )
    title.pack(pady=(0, 20))
    
    searchFrame = LabelFrame(
        frame,
        text="Search",
        font=('Arial', 12, 'bold'),
        bg=BG_COLOR,
        fg='#2c3e50',
        bd=2,
        relief=GROOVE,
        padx=20,
        pady=15
    )
    searchFrame.pack()
    
    Label(searchFrame, text="Enter search term:", font=('Arial', 11), bg=BG_COLOR).pack(side=LEFT, padx=(0, 10))
    searchEntry = Entry(searchFrame, font=('Arial', 11), width=40, bd=2, relief=SOLID)
    searchEntry.pack(side=LEFT, padx=10)
    
    resultsFrame = Frame(frame, bg=BG_COLOR)
    resultsFrame.pack(fill=BOTH, expand=True, pady=20)
    
    def performSearch():
        for widget in resultsFrame.winfo_children():
            widget.destroy()
        
        search_term = searchEntry.get().strip()
        
        if not search_term:
            messagebox.showerror("Error", "Please enter a search term!")
            return
        
        try:
            results = sqlClient.searchEmployees(search_term)
            
            if not results:
                Label(
                    resultsFrame,
                    text=f"No results found for '{search_term}'",
                    font=('Arial', 12),
                    fg='#7f8c8d',
                    bg=BG_COLOR
                ).pack(pady=20)
                return
            
            resultLabel = Label(
                resultsFrame,
                text=f"Found {len(results)} employee(s)",
                font=('Arial', 12, 'bold'),
                fg='#27ae60',
                bg=BG_COLOR
            )
            resultLabel.pack(pady=(0, 10))
            
            treeFrame = Frame(resultsFrame, bg=BG_COLOR)
            treeFrame.pack(fill=BOTH, expand=True)
            
            tree = ttk.Treeview(
                treeFrame,
                columns=("ID", "Name", "DOB", "Join Date", "Salary", "Department"),
                show='headings',
                height=15
            )
            
            tree.heading("ID", text="ID")
            tree.heading("Name", text="Name")
            tree.heading("DOB", text="Date of Birth")
            tree.heading("Join Date", text="Joining Date")
            tree.heading("Salary", text="Salary")
            tree.heading("Department", text="Department")
            
            tree.column("ID", width=50, anchor=CENTER)
            tree.column("Name", width=250, anchor=W)
            tree.column("DOB", width=120, anchor=CENTER)
            tree.column("Join Date", width=120, anchor=CENTER)
            tree.column("Salary", width=120, anchor=CENTER)
            tree.column("Department", width=200, anchor=W)
            
            for row in results:
                tree.insert("", "end", values=row)
            
            vsb = ttk.Scrollbar(treeFrame, orient=VERTICAL, command=tree.yview)
            hsb = ttk.Scrollbar(treeFrame, orient=HORIZONTAL, command=tree.xview)
            tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
            
            tree.grid(row=0, column=0, sticky=NSEW)
            vsb.grid(row=0, column=1, sticky=NS)
            hsb.grid(row=1, column=0, sticky=EW)
            
            treeFrame.grid_rowconfigure(0, weight=1)
            treeFrame.grid_columnconfigure(0, weight=1)
            
        except Exception as e:
            messagebox.showerror("Error", f"Search failed:\n{str(e)}")
    
    searchBtn = Button(
        searchFrame,
        text="🔍 Search",
        command=performSearch,
        font=('Arial', 11),
        bg=BUTTON_COLOR,
        fg='white',
        bd=0,
        padx=20,
        pady=8,
        cursor='hand2'
    )
    searchBtn.pack(side=LEFT, padx=10)
    
    backBtn = Button(
        frame,
        text="← Back to Home",
        command=homeScreen,
        font=('Arial', 11),
        bg='#95a5a6',
        fg='white',
        bd=0,
        padx=20,
        pady=10,
        cursor='hand2'
    )
    backBtn.pack(pady=10)

def exportToCSV():
    """Export all employees to CSV file."""
    try:
        employees = sqlClient.getAllEmployees()
        
        if not employees:
            messagebox.showinfo("No Data", "No employees to export!")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"employees_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
        
        if not file_path:
            return
        
        with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['ID', 'Name', 'Date of Birth', 'Joining Date', 'Salary', 'Department'])
            writer.writerows(employees)
        
        messagebox.showinfo("Success", f"Data exported successfully!\n{len(employees)} employees exported to:\n{file_path}")
        
    except Exception as e:
        messagebox.showerror("Error", f"Failed to export data:\n{str(e)}")

# Handle window close
def on_closing():
    if messagebox.askokcancel("Quit", "Do you want to quit?"):
        try:
            sqlClient.close()
        except:
            pass
        window.destroy()

window.protocol("WM_DELETE_WINDOW", on_closing)

# Start application
homeScreen()
window.mainloop()
