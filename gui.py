import tkinter as tk
from tkinter import ttk, messagebox
from main import *
from classes import *
from datetime import datetime

class MovieRentalGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Rental System")
        self.root.geometry("800x600")
        self.current_user = None
        self.current_frame = None
        insert_admins_if_not_exists()
        self.show_auth_menu()

    def clear_frame(self):
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = tk.Frame(self.root)
        self.current_frame.pack(fill="both", expand=True)

    def show_auth_menu(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Welcome to the Movie Rental Store", font=("Arial", 16)).pack(pady=20)
        tk.Button(self.current_frame, text="Sign Up", command=self.show_signup).pack(pady=5)
        tk.Button(self.current_frame, text="Login", command=self.show_login).pack(pady=5)
        tk.Button(self.current_frame, text="Exit", command=self.root.quit).pack(pady=5)

    def show_signup(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Sign Up", font=("Arial", 14)).pack(pady=10)

        fields = ["Email", "First Name", "Last Name", "Password", "Phone Number", 
                  "Residence Address", "Business Address", "Credit Card Number", "Billing Address"]
        entries = {}
        for field in fields:
            frame = tk.Frame(self.current_frame)
            frame.pack(pady=5)
            tk.Label(frame, text=field + ":").pack(side="left")
            entry = tk.Entry(frame, width=50)
            entry.pack(side="left")
            entries[field.lower().replace(" ", "_")] = entry

        def submit_signup():
            try:
                user_id = get_next_id("Users", "UserID")
                created_at = updated_at = datetime.now()
                user = User(
                    email=entries["email"].get(),
                    first_name=entries["first_name"].get(),
                    last_name=entries["last_name"].get(),
                    password=entries["password"].get(),
                    phone_number=entries["phone_number"].get(),
                    residence_address=entries["residence_address"].get(),
                    business_address=entries["business_address"].get(),
                    credit_card_number=entries["credit_card_number"].get(),
                    billing_address=entries["billing_address"].get(),
                    created_at=created_at,
                    updated_at=updated_at,
                    is_active=False,
                    user_id=user_id
                )
                user.savetoDatabase()
                messagebox.showinfo("Success", f"Sign up successful! Welcome, {user.first_name}.")
                self.current_user = user
                self.show_user_menu()
            except Exception as e:
                messagebox.showerror("Error", f"Error during sign up: {e}")

        tk.Button(self.current_frame, text="Submit", command=submit_signup).pack(pady=10)
        tk.Button(self.current_frame, text="Back", command=self.show_auth_menu).pack(pady=5)

    def show_login(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Login", font=("Arial", 14)).pack(pady=10)

        tk.Label(self.current_frame, text="Email:").pack()
        email_entry = tk.Entry(self.current_frame, width=50)
        email_entry.pack(pady=5)

        tk.Label(self.current_frame, text="Password:").pack()
        password_entry = tk.Entry(self.current_frame, width=50, show="*")
        password_entry.pack(pady=5) 

        def submit_login():
            email = email_entry.get()
            password = password_entry.get()
            admin = Admin.getAdminByEmail(email)
            if admin and admin.password == password:
                messagebox.showinfo("Success", f"Admin login successful! Welcome, {admin.first_name}.")
                admin.is_active = True
                self.current_user = admin
                self.show_admin_menu()
                return
            for user in User.getUsers():
                if user.email == email and user.password == password:
                    messagebox.showinfo("Success", f"User login successful! Welcome, {user.first_name}.")
                    user.is_active = True
                    self.current_user = user
                    self.show_user_menu()
                    return
            messagebox.showerror("Error", "Login failed. Invalid email or password.")

        tk.Button(self.current_frame, text="Submit", command=submit_login).pack(pady=10)
        tk.Button(self.current_frame, text="Back", command=self.show_auth_menu).pack(pady=5)

    def show_user_menu(self):
        self.clear_frame()
        tk.Label(self.current_frame, text=f"Welcome, {self.current_user.first_name}!", font=("Arial", 14)).pack(pady=10)
        tk.Button(self.current_frame, text="Search Movies", command=self.show_search_movies).pack(pady=5)
        tk.Button(self.current_frame, text="Check Previous Rentals", command=self.show_rentals).pack(pady=5)
        tk.Button(self.current_frame, text="Return a Movie", command=self.show_return_movie).pack(pady=5)
        tk.Button(self.current_frame, text="Log Out", command=self.logout).pack(pady=5)

    def show_admin_menu(self):
        self.clear_frame()
        tk.Label(self.current_frame, text=f"Welcome, {self.current_user.first_name}!", font=("Arial", 14)).pack(pady=10)
        tk.Button(self.current_frame, text="Manage Suppliers", command=self.show_manage_suppliers).pack(pady=5)
        tk.Button(self.current_frame, text="Manage Movie Inventory", command=self.show_manage_inventory).pack(pady=5)
        tk.Button(self.current_frame, text="View All Rentals", command=self.show_all_rentals).pack(pady=5)
        tk.Button(self.current_frame, text="Log Out", command=self.logout).pack(pady=5)

    def show_search_movies(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Search Movies", font=("Arial", 14)).pack(pady=10)
        tk.Label(self.current_frame, text="Search by:").pack()
        search_type = tk.StringVar(value="1")
        tk.Radiobutton(self.current_frame, text="Movie Name", variable=search_type, value="1").pack()
        tk.Radiobutton(self.current_frame, text="Lead Actor", variable=search_type, value="2").pack()
        tk.Radiobutton(self.current_frame, text="Release Year", variable=search_type, value="3").pack()
        tk.Radiobutton(self.current_frame, text="Genre", variable=search_type, value="4").pack()

        tk.Label(self.current_frame, text="Enter query:").pack()
        query_entry = tk.Entry(self.current_frame, width=50)
        query_entry.pack(pady=5)

        def search():
            query = query_entry.get()
            results = self.current_user.search(query)
            self.display_movie_results(results)

        tk.Button(self.current_frame, text="Search", command=search).pack(pady=5)
        tk.Button(self.current_frame, text="Back", command=self.show_user_menu).pack(pady=5)

    def display_movie_results(self, movies):
        self.clear_frame()
        tk.Label(self.current_frame, text="Search Results", font=("Arial", 14)).pack(pady=10)
        tree = ttk.Treeview(self.current_frame, columns=("ID", "Title", "Genre", "Lead Actor", "Year", "Charge", "Copies"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Title", text="Title")
        tree.heading("Genre", text="Genre")
        tree.heading("Lead Actor", text="Lead Actor")
        tree.heading("Year", text="Release Year")
        tree.heading("Charge", text="Rental Charge")
        tree.heading("Copies", text="Available/Total")
        tree.pack(fill="both", expand=True)

        for movie in movies:
            tree.insert("", "end", values=(
                movie['TapeID'],
                movie['Title'],
                movie.get('GenreName', 'N/A'),
                movie['LeadActor'],
                movie['ReleaseYear'],
                f"${movie['RentalCharge']:.2f}",
                f"{movie['AvailableCopies']}/{movie['TotalCopies']}"
            ))

        def rent():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a movie to rent.")
                return
            movie_id = tree.item(selected[0])['values'][0]
            success = rent_movie(self.current_user, movie_id)
            if success:
                self.show_user_menu()
            else:
                messagebox.showerror("Error", "Failed to rent movie.")

        tk.Button(self.current_frame, text="Rent Selected Movie", command=rent).pack(pady=5)
        tk.Button(self.current_frame, text="Back", command=self.show_user_menu).pack(pady=5)

    def show_rentals(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Your Rentals", font=("Arial", 14)).pack(pady=10)
        rentals = self.current_user.checkRentals()
        tree = ttk.Treeview(self.current_frame, columns=("Title", "Rental Date", "Due Date", "Return Date", "Status", "Charge", "Late Fee"), show="headings")
        tree.heading("Title", text="Title")
        tree.heading("Rental Date", text="Rental Date")
        tree.heading("Due Date", text="Due Date")
        tree.heading("Return Date", text="Return Date")
        tree.heading("Status", text="Status")
        tree.heading("Charge", text="Rental Charge")
        tree.heading("Late Fee", text="Late Fee")
        tree.pack(fill="both", expand=True)

        for rental in rentals:
            tree.insert("", "end", values=(
                rental['Title'],
                rental['RentalDate'],
                rental['DueDate'],
                rental.get('ReturnDate', 'Not Returned'),
                rental['Status'],
                f"${rental['RentalCharge']:.2f}",
                f"${rental['LateFee']:.2f}"
            ))

        tk.Button(self.current_frame, text="Back", command=self.show_user_menu).pack(pady=5)

    def show_return_movie(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Return a Movie", font=("Arial", 14)).pack(pady=10)
        rentals = self.current_user.checkRentals()
        active_rentals = [r for r in rentals if r['Status'] in ('Active', 'Overdue')]
        if not active_rentals:
            tk.Label(self.current_frame, text="You don't have any active rentals to return.").pack(pady=10)
            tk.Button(self.current_frame, text="Back", command=self.show_user_menu).pack(pady=5)
            return

        tree = ttk.Treeview(self.current_frame, columns=("ID", "Title", "Due Date"), show="headings")
        tree.heading("ID", text="Rental ID")
        tree.heading("Title", text="Title")
        tree.heading("Due Date", text="Due Date")
        tree.pack(fill="both", expand=True)

        for rental in active_rentals:
            tree.insert("", "end", values=(
                rental['RentalID'],
                rental['Title'],
                rental['DueDate']
            ))

        def return_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a rental to return.")
                return
            rental_id = tree.item(selected[0])['values'][0]
            success = return_movie(self.current_user, rental_id)
            if success:
                self.show_user_menu()
            else:
                messagebox.showerror("Error", "Failed to return movie.")

        tk.Button(self.current_frame, text="Return Selected Movie", command=return_selected).pack(pady=5)
        tk.Button(self.current_frame, text="Back", command=self.show_user_menu).pack(pady=5)

    def show_manage_suppliers(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Manage Suppliers", font=("Arial", 14)).pack(pady=10)
        tk.Button(self.current_frame, text="View Suppliers", command=self.view_suppliers).pack(pady=5)
        tk.Button(self.current_frame, text="Add Supplier", command=self.add_supplier).pack(pady=5)
        tk.Button(self.current_frame, text="Edit Supplier", command=self.edit_supplier).pack(pady=5)
        tk.Button(self.current_frame, text="Remove Supplier", command=self.remove_supplier).pack(pady=5)
        tk.Button(self.current_frame, text="Back", command=self.show_admin_menu).pack(pady=5)

    def view_suppliers(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Suppliers", font=("Arial", 14)).pack(pady=10)
        query = "SELECT * FROM Suppliers WHERE AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)"
        suppliers = db.execute(query, (self.current_user.email,), fetch=True)
        tree = ttk.Treeview(self.current_frame, columns=("ID", "Name", "Email", "Phone", "Address"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Name", text="Name")
        tree.heading("Email", text="Email")
        tree.heading("Phone", text="Phone")
        tree.heading("Address", text="Address")
        tree.pack(fill="both", expand=True)

        for supplier in suppliers:
            tree.insert("", "end", values=(
                supplier['SupplierID'],
                supplier['SupplierName'],
                supplier['ContactEmail'],
                supplier['ContactPhone'],
                supplier['Address']
            ))

        tk.Button(self.current_frame, text="Back", command=self.show_manage_suppliers).pack(pady=5)

    def add_supplier(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Add Supplier", font=("Arial", 14)).pack(pady=10)

        fields = ["Supplier Name", "Contact Email", "Contact Phone", "Address"]
        entries = {}
        for field in fields:
            frame = tk.Frame(self.current_frame)
            frame.pack(pady=5)
            tk.Label(frame, text=field + ":").pack(side="left")
            entry = tk.Entry(frame, width=50)
            entry.pack(side="left")
            entries[field.lower().replace(" ", "_")] = entry

        def submit():
            try:
                next_supplier_id = get_next_id("Suppliers", "SupplierID")
                admin_id_query = "SELECT AdminID FROM Admin WHERE Email = ?"
                admin_result = db.execute(admin_id_query, (self.current_user.email,), fetch=True)
                admin_id = admin_result[0]['AdminID'] if admin_result else None
                if admin_id:
                    query = """
                        INSERT INTO Suppliers (SupplierID, SupplierName, ContactEmail, ContactPhone, Address, AdminID)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """
                    params = (
                        next_supplier_id,
                        entries["supplier_name"].get(),
                        entries["contact_email"].get(),
                        entries["contact_phone"].get(),
                        entries["address"].get(),
                        admin_id
                    )
                    db.execute(query, params)
                    messagebox.showinfo("Success", "Supplier added successfully!")
                    self.show_manage_suppliers()
                else:
                    messagebox.showerror("Error", "Failed to retrieve admin ID.")
            except Exception as e:
                messagebox.showerror("Error", f"Error adding supplier: {e}")

        tk.Button(self.current_frame, text="Submit", command=submit).pack(pady=10)
        tk.Button(self.current_frame, text="Back", command=self.show_manage_suppliers).pack(pady=5)

    def edit_supplier(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Edit Supplier", font=("Arial", 14)).pack(pady=10)
        query = "SELECT * FROM Suppliers WHERE AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)"
        suppliers = db.execute(query, (self.current_user.email,), fetch=True)
        if not suppliers:
            tk.Label(self.current_frame, text="No suppliers found.").pack(pady=10)
            tk.Button(self.current_frame, text="Back", command=self.show_manage_suppliers).pack(pady=5)
            return

        tree = ttk.Treeview(self.current_frame, columns=("ID", "Name", "Email", "Phone", "Address"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Name", text="Name")
        tree.heading("Email", text="Email")
        tree.heading("Phone", text="Phone")
        tree.heading("Address", text="Address")
        tree.pack(fill="both", expand=True)

        for supplier in suppliers:
            tree.insert("", "end", values=(
                supplier['SupplierID'],
                supplier['SupplierName'],
                supplier['ContactEmail'],
                supplier['ContactPhone'],
                supplier['Address']
            ))

        def edit_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a supplier to edit.")
                return
            supplier_id = tree.item(selected[0])['values'][0]
            supplier = db.execute(
                "SELECT * FROM Suppliers WHERE SupplierID = ? AND AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)",
                (supplier_id, self.current_user.email), fetch=True
            )[0]

            self.clear_frame()
            tk.Label(self.current_frame, text="Edit Supplier", font=("Arial", 14)).pack(pady=10)
            fields = ["Supplier Name", "Contact Email", "Contact Phone", "Address"]
            entries = {}
            # Map entry keys to supplier dictionary keys
            field_to_supplier_key = {
                "supplier_name": "SupplierName",
                "contact_email": "ContactEmail",
                "contact_phone": "ContactPhone",
                "address": "Address"
            }
            for field in fields:
                frame = tk.Frame(self.current_frame)
                frame.pack(pady=5)
                tk.Label(frame, text=field + ":").pack(side="left")
                entry = tk.Entry(frame, width=50)
                key = field.lower().replace(" ", "_")
                entry.insert(0, supplier[field_to_supplier_key[key]])
                entry.pack(side="left")
                entries[key] = entry

            def submit_edit():
                try:
                    update_query = """
                        UPDATE Suppliers 
                        SET SupplierName = ?, ContactEmail = ?, ContactPhone = ?, Address = ?
                        WHERE SupplierID = ? AND AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                    """
                    update_params = (
                        entries["supplier_name"].get(),
                        entries["contact_email"].get(),
                        entries["contact_phone"].get(),
                        entries["address"].get(),
                        supplier_id,
                        self.current_user.email
                    )
                    db.execute(update_query, update_params)
                    messagebox.showinfo("Success", "Supplier updated successfully!")
                    self.show_manage_suppliers()
                except Exception as e:
                    messagebox.showerror("Error", f"Error updating supplier: {e}")

            tk.Button(self.current_frame, text="Submit", command=submit_edit).pack(pady=10)
            tk.Button(self.current_frame, text="Back", command=self.edit_supplier).pack(pady=5)

        tk.Button(self.current_frame, text="Edit Selected Supplier", command=edit_selected).pack(pady=5)
        tk.Button(self.current_frame, text="Back", command=self.show_manage_suppliers).pack(pady=5)

    def remove_supplier(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Remove Supplier", font=("Arial", 14)).pack(pady=10)
        query = "SELECT * FROM Suppliers WHERE AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)"
        suppliers = db.execute(query, (self.current_user.email,), fetch=True)
        if not suppliers:
            tk.Label(self.current_frame, text="No suppliers found.").pack(pady=10)
            tk.Button(self.current_frame, text="Back", command=self.show_manage_suppliers).pack(pady=5)
            return

        tree = ttk.Treeview(self.current_frame, columns=("ID", "Name", "Email", "Phone", "Address"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Name", text="Name")
        tree.heading("Email", text="Email")
        tree.heading("Phone", text="Phone")
        tree.heading("Address", text="Address")
        tree.pack(fill="both", expand=True)

        for supplier in suppliers:
            tree.insert("", "end", values=(
                supplier['SupplierID'],
                supplier['SupplierName'],
                supplier['ContactEmail'],
                supplier['ContactPhone'],
                supplier['Address']
            ))

        def remove_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a supplier to remove.")
                return
            supplier_id = tree.item(selected[0])['values'][0]
            if messagebox.askyesno("Confirm", "Are you sure you want to remove this supplier?"):
                try:
                    delete_query = """
                        DELETE FROM Suppliers 
                        WHERE SupplierID = ? AND AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                    """
                    db.execute(delete_query, (supplier_id, self.current_user.email))
                    messagebox.showinfo("Success", "Supplier removed successfully!")
                    self.show_manage_suppliers()
                except Exception as e:
                    messagebox.showerror("Error", f"Error removing supplier: {e}")

        tk.Button(self.current_frame, text="Remove Selected Supplier", command=remove_selected).pack(pady=5)
        tk.Button(self.current_frame, text="Back", command=self.show_manage_suppliers).pack(pady=5)

    def show_manage_inventory(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Manage Movie Inventory", font=("Arial", 14)).pack(pady=10)
        tk.Button(self.current_frame, text="View Movies", command=self.view_movies).pack(pady=5)
        tk.Button(self.current_frame, text="Add Movie", command=self.add_movie).pack(pady=5)
        tk.Button(self.current_frame, text="Edit Movie", command=self.edit_movie).pack(pady=5)
        tk.Button(self.current_frame, text="Remove Movie", command=self.remove_movie).pack(pady=5)
        tk.Button(self.current_frame, text="Back", command=self.show_admin_menu).pack(pady=5)

    def view_movies(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Movies", font=("Arial", 14)).pack(pady=10)
        query = """
            SELECT mt.*, s.SupplierName, g.GenreName 
            FROM MovieTapes mt
            JOIN Suppliers s ON mt.SupplierID = s.SupplierID
            JOIN Genres g ON mt.GenreID = g.GenreID
            WHERE s.AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
        """
        movies = db.execute(query, (self.current_user.email,), fetch=True)
        tree = ttk.Treeview(self.current_frame, columns=("ID", "Title", "Supplier", "Genre", "Lead Actor", "Year", "Charge", "Copies"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Title", text="Title")
        tree.heading("Supplier", text="Supplier")
        tree.heading("Genre", text="Genre")
        tree.heading("Lead Actor", text="Lead Actor")
        tree.heading("Year", text="Release Year")
        tree.heading("Charge", text="Rental Charge")
        tree.heading("Copies", text="Available/Total")
        tree.pack(fill="both", expand=True)

        for movie in movies:
            tree.insert("", "end", values=(
                movie['TapeID'],
                movie['Title'],
                movie['SupplierName'],
                movie['GenreName'],
                movie['LeadActor'],
                movie['ReleaseYear'],
                f"${movie['RentalCharge']:.2f}",
                f"{movie['AvailableCopies']}/{movie['TotalCopies']}"
            ))

        tk.Button(self.current_frame, text="Back", command=self.show_manage_inventory).pack(pady=5)

    def add_movie(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Add Movie", font=("Arial", 14)).pack(pady=10)
        supplier_query = """
            SELECT SupplierID, SupplierName 
            FROM Suppliers 
            WHERE AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
        """
        suppliers = db.execute(supplier_query, (self.current_user.email,), fetch=True)
        if not suppliers:
            tk.Label(self.current_frame, text="You need to add a supplier first before adding movies.").pack(pady=10)
            tk.Button(self.current_frame, text="Back", command=self.show_manage_inventory).pack(pady=5)
            return

        tk.Label(self.current_frame, text="Select Supplier:").pack()
        supplier_var = tk.StringVar()
        supplier_menu = ttk.Combobox(self.current_frame, textvariable=supplier_var, state="readonly")
        supplier_menu['values'] = [f"{s['SupplierID']}: {s['SupplierName']}" for s in suppliers]
        supplier_menu.pack(pady=5)

        genre_query = "SELECT GenreID, GenreName FROM Genres"
        genres = db.execute(genre_query, fetch=True)
        tk.Label(self.current_frame, text="Select Genre:").pack()
        genre_var = tk.StringVar()
        genre_menu = ttk.Combobox(self.current_frame, textvariable=genre_var, state="readonly")
        genre_menu['values'] = [f"{g['GenreID']}: {g['GenreName']}" for g in genres]
        genre_menu.pack(pady=5)

        fields = ["Title", "Rental Charge", "Lead Actor", "Release Year", "Total Copies"]
        entries = {}
        for field in fields:
            frame = tk.Frame(self.current_frame)
            frame.pack(pady=5)
            tk.Label(frame, text=field + ":").pack(side="left")
            entry = tk.Entry(frame, width=50)
            entry.pack(side="left")
            entries[field.lower().replace(" ", "_")] = entry

        def submit():
            try:
                supplier_id = supplier_var.get().split(":")[0]
                genre_id = genre_var.get().split(":")[0]
                total_copies = int(entries["total_copies"].get())
                query = """
                    INSERT INTO MovieTapes (TapeID, Title, RentalCharge, SupplierID, GenreID, LeadActor,
                                            ReleaseYear, TotalCopies, AvailableCopies, CreatedAt, UpdatedAt)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """
                params = (
                    get_next_id("MovieTapes", "TapeID"),
                    entries["title"].get(),
                    float(entries["rental_charge"].get()),
                    supplier_id,
                    genre_id,
                    entries["lead_actor"].get(),
                    int(entries["release_year"].get()),
                    total_copies,
                    total_copies,
                    datetime.now(),
                    datetime.now()
                )
                db.execute(query, params)
                messagebox.showinfo("Success", "Movie added successfully!")
                self.show_manage_inventory()
            except Exception as e:
                messagebox.showerror("Error", f"Error adding movie: {e}")

        tk.Button(self.current_frame, text="Submit", command=submit).pack(pady=10)
        tk.Button(self.current_frame, text="Back", command=self.show_manage_inventory).pack(pady=5)

    def edit_movie(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Edit Movie", font=("Arial", 14)).pack(pady=10)
        query = """
            SELECT mt.*, s.SupplierName 
            FROM MovieTapes mt
            JOIN Suppliers s ON mt.SupplierID = s.SupplierID
            WHERE s.AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
        """
        movies = db.execute(query, (self.current_user.email,), fetch=True)
        if not movies:
            tk.Label(self.current_frame, text="No movies found.").pack(pady=10)
            tk.Button(self.current_frame, text="Back", command=self.show_manage_inventory).pack(pady=5)
            return

        tree = ttk.Treeview(self.current_frame, columns=("ID", "Title", "Supplier", "Lead Actor", "Year", "Charge", "Copies"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Title", text="Title")
        tree.heading("Supplier", text="Supplier")
        tree.heading("Lead Actor", text="Lead Actor")
        tree.heading("Year", text="Release Year")
        tree.heading("Charge", text="Rental Charge")
        tree.heading("Copies", text="Available/Total")
        tree.pack(fill="both", expand=True)

        for movie in movies:
            tree.insert("", "end", values=(
                movie['TapeID'],
                movie['Title'],
                movie['SupplierName'],
                movie['LeadActor'],
                movie['ReleaseYear'],
                f"${movie['RentalCharge']:.2f}",
                f"{movie['AvailableCopies']}/{movie['TotalCopies']}"
            ))

        def edit_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a movie to edit.")
                return
            tape_id = tree.item(selected[0])['values'][0]
            movie = db.execute(
                """
                SELECT mt.*, s.SupplierName 
                FROM MovieTapes mt
                JOIN Suppliers s ON mt.SupplierID = s.SupplierID
                WHERE mt.TapeID = ? AND s.AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                """,
                (tape_id, self.current_user.email), fetch=True
            )[0]

            self.clear_frame()
            tk.Label(self.current_frame, text="Edit Movie", font=("Arial", 14)).pack(pady=10)
            fields = ["Title", "Rental Charge", "Lead Actor", "Release Year", "Total Copies"]
            entries = {}
            # Map entry keys to movie dictionary keys
            field_to_movie_key = {
                "title": "Title",
                "rental_charge": "RentalCharge",
                "lead_actor": "LeadActor",
                "release_year": "ReleaseYear",
                "total_copies": "TotalCopies"
            }
            for field in fields:
                frame = tk.Frame(self.current_frame)
                frame.pack(pady=5)
                tk.Label(frame, text=field + ":").pack(side="left")
                entry = tk.Entry(frame, width=50)
                key = field.lower().replace(" ", "_")
                entry.insert(0, movie[field_to_movie_key[key]])
                entry.pack(side="left")
                entries[key] = entry

            def submit_edit():
                try:
                    current_rented = movie['TotalCopies'] - movie['AvailableCopies']
                    new_total_copies = int(entries["total_copies"].get())
                    new_available_copies = new_total_copies - current_rented
                    update_query = """
                        UPDATE MovieTapes 
                        SET Title = ?, RentalCharge = ?, LeadActor = ?, 
                            ReleaseYear = ?, TotalCopies = ?, AvailableCopies = ?,
                            UpdatedAt = ?
                        WHERE TapeID = ? AND SupplierID IN (
                            SELECT SupplierID FROM Suppliers 
                            WHERE AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                        )
                    """
                    update_params = (
                        entries["title"].get(),
                        float(entries["rental_charge"].get()),
                        entries["lead_actor"].get(),
                        int(entries["release_year"].get()),
                        new_total_copies,
                        new_available_copies,
                        datetime.now(),
                        tape_id,
                        self.current_user.email
                    )
                    db.execute(update_query, update_params)
                    messagebox.showinfo("Success", "Movie updated successfully!")
                    self.show_manage_inventory()
                except Exception as e:
                    messagebox.showerror("Error", f"Error updating movie: {e}")

            tk.Button(self.current_frame, text="Submit", command=submit_edit).pack(pady=10)
            tk.Button(self.current_frame, text="Back", command=self.edit_movie).pack(pady=5)

        tk.Button(self.current_frame, text="Edit Selected Movie", command=edit_selected).pack(pady=5)
        tk.Button(self.current_frame, text="Back", command=self.show_manage_inventory).pack(pady=5)

    def remove_movie(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Remove Movie", font=("Arial", 14)).pack(pady=10)
        query = """
            SELECT mt.*, s.SupplierName 
            FROM MovieTapes mt
            JOIN Suppliers s ON mt.SupplierID = s.SupplierID
            WHERE s.AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
        """
        movies = db.execute(query, (self.current_user.email,), fetch=True)
        if not movies:
            tk.Label(self.current_frame, text="No movies found.").pack(pady=10)
            tk.Button(self.current_frame, text="Back", command=self.show_manage_inventory).pack(pady=5)
            return

        tree = ttk.Treeview(self.current_frame, columns=("ID", "Title", "Supplier", "Lead Actor", "Year", "Charge", "Copies"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Title", text="Title")
        tree.heading("Supplier", text="Supplier")
        tree.heading("Lead Actor", text="Lead Actor")
        tree.heading("Year", text="Release Year")
        tree.heading("Charge", text="Rental Charge")
        tree.heading("Copies", text="Available/Total")
        tree.pack(fill="both", expand=True)

        for movie in movies:
            tree.insert("", "end", values=(
                movie['TapeID'],
                movie['Title'],
                movie['SupplierName'],
                movie['LeadActor'],
                movie['ReleaseYear'],
                f"${movie['RentalCharge']:.2f}",
                f"{movie['AvailableCopies']}/{movie['TotalCopies']}"
            ))

        def remove_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a movie to remove.")
                return
            tape_id = tree.item(selected[0])['values'][0]
            rental_check_query = """
                SELECT COUNT(*) as ActiveRentals 
                FROM Rentals 
                WHERE TapeID = ? AND Status IN ('Active', 'Overdue')
            """
            rental_check = db.execute(rental_check_query, (tape_id,), fetch=True)
            if rental_check[0]['ActiveRentals'] > 0:
                messagebox.showerror("Error", "Cannot remove movie - there are active rentals for this movie.")
                return
            if messagebox.askyesno("Confirm", "Are you sure you want to remove this movie?"):
                try:
                    delete_query = """
                        DELETE FROM MovieTapes 
                        WHERE TapeID = ? AND SupplierID IN (
                            SELECT SupplierID FROM Suppliers 
                            WHERE AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                        )
                    """
                    db.execute(delete_query, (tape_id, self.current_user.email))
                    messagebox.showinfo("Success", "Movie removed successfully!")
                    self.show_manage_inventory()
                except Exception as e:
                    messagebox.showerror("Error", f"Error removing movie: {e}")

        tk.Button(self.current_frame, text="Remove Selected Movie", command=remove_selected).pack(pady=5)
        tk.Button(self.current_frame, text="Back", command=self.show_manage_inventory).pack(pady=5)

    def show_all_rentals(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="All Rentals", font=("Arial", 14)).pack(pady=10)
        query = """
            SELECT r.*, u.FirstName, u.LastName, mt.Title
            FROM Rentals r
            JOIN Users u ON r.UserID = u.UserID
            JOIN MovieTapes mt ON r.TapeID = mt.TapeID
            ORDER BY r.RentalDate DESC
        """
        rentals = db.execute(query, fetch=True)
        if not rentals:
            tk.Label(self.current_frame, text="No rentals found.").pack(pady=10)
            tk.Button(self.current_frame, text="Back", command=self.show_admin_menu).pack(pady=5)
            return

        tree = ttk.Treeview(self.current_frame, columns=("ID", "User", "Title", "Rental Date", "Due Date", "Status"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("User", text="User")
        tree.heading("Title", text="Title")
        tree.heading("Rental Date", text="Rental Date")
        tree.heading("Due Date", text="Due Date")
        tree.heading("Status", text="Status")
        tree.pack(fill="both", expand=True)

        for rental in rentals:
            tree.insert("", "end", values=(
                rental['RentalID'],
                f"{rental['FirstName']} {rental['LastName']}",
                rental['Title'],
                rental['RentalDate'],
                rental['DueDate'],
                rental['Status']
            ))

        tk.Button(self.current_frame, text="Back", command=self.show_admin_menu).pack(pady=5)

    def logout(self):
        self.current_user.is_active = False
        messagebox.showinfo("Success", "Logged out.")
        self.current_user = None
        self.show_auth_menu()

if __name__ == "__main__":
    import db
    root = tk.Tk()
    app = MovieRentalGUI(root)
    root.mainloop()