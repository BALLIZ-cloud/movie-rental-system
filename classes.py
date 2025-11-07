import db
from enum import Enum
from datetime import datetime

def get_next_id(table, id_column):
    try:
        query = f"SELECT ISNULL(MAX({id_column}), 0) + 1 AS NextID FROM {table}"
        result = db.execute(query, fetch=True)
        next_id = result[0]['NextID'] if result else 1
        return next_id
    except Exception as e:
        print(f"Error getting next ID: {e}")
        return 1

class Admin:
    def __init__(self, email, first_name, last_name, password, phone_number,
                 created_at, updated_at, is_active: bool):
        self.email = email
        self.first_name = first_name
        self.last_name = last_name
        self.password = password
        self.phone_number = phone_number
        self.created_at = created_at
        self.updated_at = updated_at
        self.is_active = is_active

    def savetoDatabase(self):
        query = """
            INSERT INTO Admin (Email, FirstName, LastName, Password, PhoneNumber, CreatedAt, UpdatedAt, IsActive)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            self.email,
            self.first_name,
            self.last_name,
            self.password,
            self.phone_number,
            self.created_at,
            self.updated_at,
            int(self.is_active)
        )
        db.execute(query, params)
        
    def manageSuppliers(self):
        while True:
            print("\nSupplier Management")
            print("1. View Suppliers")
            print("2. Add Supplier")
            print("3. Edit Supplier")
            print("4. Remove Supplier")
            print("5. Back")
            
            choice = input("Choose an option: ")
            
            if choice == '1':
                # View suppliers (existing functionality)
                query = "SELECT * FROM Suppliers WHERE AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)"
                params = (self.email,)
                suppliers = db.execute(query, params, fetch=True)
                display_suppliers(suppliers)
                
            elif choice == '2':
                # Add supplier
                print("\nAdd New Supplier")
                next_supplier_id = get_next_id("Suppliers", "SupplierID")
                supplier_name = input("Enter supplier name: ")
                contact_email = input("Enter contact email: ")
                contact_phone = input("Enter contact phone: ")
                address = input("Enter address: ")
                
                
                # Get admin ID
                admin_id_query = "SELECT AdminID FROM Admin WHERE Email = ?"
                admin_result = db.execute(admin_id_query, (self.email,), fetch=True)
                admin_id = admin_result[0]['AdminID'] if admin_result else None
                
                if admin_id:
                    
                    new_supplier = Supplier(
                        supplier_id=next_supplier_id,
                        supplier_name=supplier_name,
                        contact_email=contact_email,
                        contact_phone=contact_phone,
                        address=address,
                        admin_id=admin_id
                    )
                    new_supplier.savetoDatabase()
                    print("Supplier added successfully!")
                
            elif choice == '3':
                # Edit supplier
                print("\nEdit Supplier")
                query = "SELECT * FROM Suppliers WHERE AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)"
                params = (self.email,)
                suppliers = db.execute(query, params, fetch=True)
                
                if not suppliers:
                    print("No suppliers found.")
                    continue
                    
                display_suppliers(suppliers)
                supplier_id = input("Enter Supplier ID to edit: ")
                
                # Verify supplier exists and belongs to admin
                verify_query = """
                    SELECT * FROM Suppliers 
                    WHERE SupplierID = ? AND AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                """
                verify_params = (supplier_id, self.email)
                supplier = db.execute(verify_query, verify_params, fetch=True)
                
                if not supplier:
                    print("Invalid Supplier ID or you don't have permission to edit this supplier.")
                    continue
                    
                print("\nEnter new details (press Enter to keep current value):")
                new_name = input("Enter new name: ") or supplier[0]['SupplierName']
                new_email = input("Enter new email: ") or supplier[0]['ContactEmail']
                new_phone = input("Enter new phone: ") or supplier[0]['ContactPhone']
                new_address = input("Enter new address: ") or supplier[0]['Address']
                
                update_query = """
                    UPDATE Suppliers 
                    SET SupplierName = ?, ContactEmail = ?, ContactPhone = ?, Address = ?
                    WHERE SupplierID = ? AND AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                """
                update_params = (new_name, new_email, new_phone, new_address, supplier_id, self.email)
                db.execute(update_query, update_params)
                print("Supplier updated successfully!")
                
            elif choice == '4':
                # Remove supplier
                print("\nRemove Supplier")
                query = "SELECT * FROM Suppliers WHERE AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)"
                params = (self.email,)
                suppliers = db.execute(query, params, fetch=True)
                
                if not suppliers:
                    print("No suppliers found.")
                    continue
                    
                display_suppliers(suppliers)
                supplier_id = input("Enter Supplier ID to remove: ")
                
                # Verify supplier exists and belongs to admin
                verify_query = """
                    SELECT * FROM Suppliers 
                    WHERE SupplierID = ? AND AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                """
                verify_params = (supplier_id, self.email)
                supplier = db.execute(verify_query, verify_params, fetch=True)
                
                if not supplier:
                    print("Invalid Supplier ID or you don't have permission to remove this supplier.")
                    continue
                    
                confirm = input("Are you sure you want to remove this supplier? (y/n): ")
                if confirm.lower() == 'y':
                    delete_query = """
                        DELETE FROM Suppliers 
                        WHERE SupplierID = ? AND AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                    """
                    delete_params = (supplier_id, self.email)
                    db.execute(delete_query, delete_params)
                    print("Supplier removed successfully!")
                
            elif choice == '5':
                break
            else:
                print("Invalid option. Please try again.")

    def manageMovieInventory(self):
        while True:
            print("\nMovie Inventory Management")
            print("1. View Movies")
            print("2. Add Movie")
            print("3. Edit Movie")
            print("4. Remove Movie")
            print("5. Back")
            
            choice = input("Choose an option: ")
            
            if choice == '1':
                # View movies (existing functionality)
                query = """
                    SELECT mt.*, s.SupplierName, g.GenreName 
                    FROM MovieTapes mt
                    JOIN Suppliers s ON mt.SupplierID = s.SupplierID
                    JOIN Genres g ON mt.GenreID = g.GenreID
                    WHERE s.AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                """
                params = (self.email,)
                movies = db.execute(query, params, fetch=True)
                display_movies(movies)
                
            elif choice == '2':
                # Add movie
                print("\nAdd New Movie")
                
                # First, show available suppliers for this admin
                supplier_query = """
                    SELECT SupplierID, SupplierName 
                    FROM Suppliers 
                    WHERE AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                """
                suppliers = db.execute(supplier_query, (self.email,), fetch=True)
                
                if not suppliers:
                    print("You need to add a supplier first before adding movies.")
                    continue
                    
                print("\nAvailable Suppliers:")
                for supplier in suppliers:
                    print(f"ID: {supplier['SupplierID']}, Name: {supplier['SupplierName']}")
                
                supplier_id = input("Enter Supplier ID: ")
                
                # Verify supplier belongs to admin
                if not any(s['SupplierID'] == int(supplier_id) for s in suppliers):
                    print("Invalid Supplier ID or you don't have permission to add movies to this supplier.")
                    continue
                
                # Show available genres
                genre_query = "SELECT GenreID, GenreName FROM Genres"
                genres = db.execute(genre_query, fetch=True)
                print("\nAvailable Genres:")
                for genre in genres:
                    print(f"ID: {genre['GenreID']}, Name: {genre['GenreName']}")
                
                # Get movie details
                title = input("Enter movie title: ")
                rental_charge = float(input("Enter rental charge: "))
                genre_id = input("Enter Genre ID: ")
                lead_actor = input("Enter lead actor: ")
                release_year = int(input("Enter release year: "))
                total_copies = int(input("Enter total number of copies: "))
                
                # Create new movie
                new_movie = MovieTape(
                    title=title,
                    rental_charge=rental_charge,
                    supplier_id=supplier_id,
                    genre_id=genre_id,
                    lead_actor=lead_actor,
                    release_year=release_year,
                    total_copies=total_copies,
                    available_copies=total_copies,  # Initially all copies are available
                    created_at=datetime.now(),
                    updated_at=datetime.now()
                )
                new_movie.savetoDatabase()
                print("Movie added successfully!")
                
            elif choice == '3':
                # Edit movie
                print("\nEdit Movie")
                query = """
                    SELECT mt.*, s.SupplierName 
                    FROM MovieTapes mt
                    JOIN Suppliers s ON mt.SupplierID = s.SupplierID
                    WHERE s.AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                """
                params = (self.email,)
                movies = db.execute(query, params, fetch=True)
                
                if not movies:
                    print("No movies found.")
                    continue
                    
                display_movies(movies)
                tape_id = input("Enter Movie ID to edit: ")
                
                # Verify movie exists and belongs to admin's supplier
                verify_query = """
                    SELECT mt.*, s.SupplierName 
                    FROM MovieTapes mt
                    JOIN Suppliers s ON mt.SupplierID = s.SupplierID
                    WHERE mt.TapeID = ? AND s.AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                """
                verify_params = (tape_id, self.email)
                movie = db.execute(verify_query, verify_params, fetch=True)
                
                if not movie:
                    print("Invalid Movie ID or you don't have permission to edit this movie.")
                    continue
                
                print("\nEnter new details (press Enter to keep current value):")
                new_title = input("Enter new title: ") or movie[0]['Title']
                new_rental_charge = input("Enter new rental charge: ") or movie[0]['RentalCharge']
                new_lead_actor = input("Enter new lead actor: ") or movie[0]['LeadActor']
                new_release_year = input("Enter new release year: ") or movie[0]['ReleaseYear']
                new_total_copies = input("Enter new total copies: ") or movie[0]['TotalCopies']
                
                # Calculate new available copies
                current_rented = movie[0]['TotalCopies'] - movie[0]['AvailableCopies']
                new_available_copies = int(new_total_copies) - current_rented if new_total_copies else movie[0]['AvailableCopies']
                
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
                    new_title, new_rental_charge, new_lead_actor,
                    new_release_year, new_total_copies, new_available_copies,
                    datetime.now(), tape_id, self.email
                )
                db.execute(update_query, update_params)
                print("Movie updated successfully!")
                
            elif choice == '4':
                # Remove movie
                print("\nRemove Movie")
                query = """
                    SELECT mt.*, s.SupplierName 
                    FROM MovieTapes mt
                    JOIN Suppliers s ON mt.SupplierID = s.SupplierID
                    WHERE s.AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                """
                params = (self.email,)
                movies = db.execute(query, params, fetch=True)
                
                if not movies:
                    print("No movies found.")
                    continue
                    
                display_movies(movies)
                tape_id = input("Enter Movie ID to remove: ")
                
                # Verify movie exists and belongs to admin's supplier
                verify_query = """
                    SELECT mt.* FROM MovieTapes mt
                    JOIN Suppliers s ON mt.SupplierID = s.SupplierID
                    WHERE mt.TapeID = ? AND s.AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                """
                verify_params = (tape_id, self.email)
                movie = db.execute(verify_query, verify_params, fetch=True)
                
                if not movie:
                    print("Invalid Movie ID or you don't have permission to remove this movie.")
                    continue
                
                # Check if movie has any active rentals
                rental_check_query = """
                    SELECT COUNT(*) as ActiveRentals 
                    FROM Rentals 
                    WHERE TapeID = ? AND Status IN ('Active', 'Overdue')
                """
                rental_check = db.execute(rental_check_query, (tape_id,), fetch=True)
                
                if rental_check[0]['ActiveRentals'] > 0:
                    print("Cannot remove movie - there are active rentals for this movie.")
                    continue
                    
                confirm = input("Are you sure you want to remove this movie? (y/n): ")
                if confirm.lower() == 'y':
                    delete_query = """
                        DELETE FROM MovieTapes 
                        WHERE TapeID = ? AND SupplierID IN (
                            SELECT SupplierID FROM Suppliers 
                            WHERE AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)
                        )
                    """
                    delete_params = (tape_id, self.email)
                    db.execute(delete_query, delete_params)
                    print("Movie removed successfully!")
                
            elif choice == '5':
                break
            else:
                print("Invalid option. Please try again.")

    @classmethod
    def getAdminByEmail(cls, email):
        query = "SELECT * FROM Admin WHERE Email = ?"
        params = (email,)
        result = db.execute(query, params, fetch=True)
        if result:
            data = result[0]
            return cls(
                email=data['Email'],
                first_name=data['FirstName'],
                last_name=data['LastName'],
                password=data['Password'],
                phone_number=data['PhoneNumber'],
                created_at=data['CreatedAt'],
                updated_at=data['UpdatedAt'],
                is_active=bool(data['IsActive'])
            )
        return None


class User:
    def __init__(self, email, first_name, last_name, password, phone_number,
                 residence_address, business_address, credit_card_number,
                 billing_address, created_at, updated_at, is_active=False, user_id=None):
        self.email = email
        self.first_name = first_name
        self.last_name = last_name
        self.password = password
        self.phone_number = phone_number
        self.residence_address = residence_address
        self.business_address = business_address
        self.credit_card_number = credit_card_number
        self.billing_address = billing_address
        self.created_at = created_at
        self.updated_at = updated_at
        self.is_active = is_active
        self.user_id = user_id

    def savetoDatabase(self):
        query = """
            INSERT INTO Users (UserID, Email, FirstName, LastName, Password, PhoneNumber, ResidenceAddress,
                               BusinessAddress, CreditCardNumber, BillingAddress, CreatedAt, UpdatedAt, IsActive)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            self.user_id,
            self.email,
            self.first_name,
            self.last_name,
            self.password,
            self.phone_number,
            self.residence_address,
            self.business_address,
            self.credit_card_number,
            self.billing_address,
            self.created_at,
            self.updated_at,
            int(self.is_active)
        )
        db.execute(query, params)

    def search(self, query):
        search_query = f"%{query}%"
        sql = """
            SELECT mt.*, g.GenreName FROM MovieTapes mt
            JOIN Genres g ON mt.GenreID = g.GenreID
            WHERE mt.Title LIKE ? OR mt.LeadActor LIKE ? OR CAST(mt.ReleaseYear AS VARCHAR) LIKE ? OR g.GenreName LIKE ?
        """
        params = (search_query, search_query, search_query, search_query)
        return db.execute(sql, params, fetch=True)

    def checkRentals(self):
        query = """
            SELECT r.*, mt.Title FROM Rentals r
            JOIN MovieTapes mt ON r.TapeID = mt.TapeID
            WHERE r.UserID = (SELECT UserID FROM Users WHERE Email = ?)
        """
        params = (self.email,)
        return db.execute(query, params, fetch=True)

    def getID(self):
        query = "SELECT UserID FROM Users WHERE Email = ?"
        params = (self.email,)
        result = db.execute(query, params, fetch=True)
        return result[0]['UserID'] if result else None

    @classmethod
    def getUsers(cls):
        query = "SELECT * FROM Users"
        users_data = db.execute(query, fetch=True)
        users = []
        for data in users_data:
            user = cls(
                email=data['Email'],
                first_name=data['FirstName'],
                last_name=data['LastName'],
                password=data['Password'],
                phone_number=data['PhoneNumber'],
                residence_address=data['ResidenceAddress'],
                business_address=data['BusinessAddress'],
                credit_card_number=data['CreditCardNumber'],
                billing_address=data['BillingAddress'],
                created_at=data['CreatedAt'],
                updated_at=data['UpdatedAt'],
                is_active=bool(data.get('IsActive', 0)),
                user_id=data['UserID']
            )
            users.append(user)
        return users


class Supplier:
    def __init__(self, supplier_name, contact_email,
                 contact_phone, address, admin_id=None, supplier_id=None):
        self.supplier_id = supplier_id
        self.supplier_name = supplier_name
        self.contact_email = contact_email
        self.contact_phone = contact_phone
        self.address = address
        self.admin_id = admin_id

    def savetoDatabase(self):
        query = """
            INSERT INTO Suppliers (SupplierID, SupplierName, ContactEmail, ContactPhone, Address, AdminID)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (
            self.supplier_id,
            self.supplier_name,
            self.contact_email,
            self.contact_phone,
            self.address,
            self.admin_id
        )
        db.execute(query, params)

    @classmethod
    def getAllSuppliers(cls):
        query = "SELECT * FROM Suppliers"
        data = db.execute(query, fetch=True)
        suppliers = []
        for row in data:
            supplier = cls(
                supplier_name=row['SupplierName'],
                contact_email=row['ContactEmail'],
                contact_phone=row['ContactPhone'],
                address=row['Address'],
                admin_id=row['AdminID']
            )
            suppliers.append(supplier)
        return suppliers


class Genre:
    def __init__(self, genre_name, description, genre_id=None):
        self.genre_name = genre_name
        self.description = description
        self.genre_id = genre_id

    def savetoDatabase(self):
        query = """
            INSERT INTO Genres (GenreName, Description)
            VALUES (?, ?)
        """
        params = (self.genre_name, self.description)
        db.execute(query, params)

    @classmethod
    def getAllGenres(cls):
        query = "SELECT * FROM Genres"
        data = db.execute(query, fetch=True)
        genres = []
        for row in data:
            genre = cls(
                genre_name=row['GenreName'],
                description=row['Description'],
                genre_id=row['GenreID']
            )
            genres.append(genre)
        return genres


class MovieTape:
    def __init__(self, title, rental_charge, supplier_id, genre_id,
                 lead_actor, release_year, total_copies, available_copies,
                 created_at, updated_at, tape_id=None):
        self.tape_id = tape_id
        self.title = title
        self.rental_charge = rental_charge
        self.supplier_id = supplier_id
        self.genre_id = genre_id
        self.lead_actor = lead_actor
        self.release_year = release_year
        self.total_copies = total_copies
        self.available_copies = available_copies
        self.created_at = created_at
        self.updated_at = updated_at

    def savetoDatabase(self):
        if not self.tape_id:
            self.tape_id = get_next_id("MovieTapes", "TapeID")
            
        query = """
            INSERT INTO MovieTapes (TapeID, Title, RentalCharge, SupplierID, GenreID, LeadActor,
                                    ReleaseYear, TotalCopies, AvailableCopies, CreatedAt, UpdatedAt)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            self.tape_id,
            self.title,
            self.rental_charge,
            self.supplier_id,
            self.genre_id,
            self.lead_actor,
            self.release_year,
            self.total_copies,
            self.available_copies,
            self.created_at,
            self.updated_at
        )
        db.execute(query, params)

    @classmethod
    def getAllMovies(cls):
        query = "SELECT * FROM MovieTapes"
        data = db.execute(query, fetch=True)
        movies = []
        for row in data:
            movie = cls(
                title=row['Title'],
                rental_charge=row['RentalCharge'],
                supplier_id=row['SupplierID'],
                genre_id=row['GenreID'],
                lead_actor=row['LeadActor'],
                release_year=row['ReleaseYear'],
                total_copies=row['TotalCopies'],
                available_copies=row['AvailableCopies'],
                created_at=row['CreatedAt'],
                updated_at=row['UpdatedAt']
            )
            movies.append(movie)
        return movies


class RentalStatus(Enum):
    ONGOING = "Active"
    RETURNED = "Returned"
    LATE = "Overdue"


class Rental:
    def __init__(self, rental_id , user_id, tape_id, rental_date, due_date,
                 return_date, rental_charge, late_fee, status: RentalStatus):
        self.rental_id = rental_id
        self.user_id = user_id
        self.tape_id = tape_id
        self.rental_date = rental_date
        self.due_date = due_date
        self.return_date = return_date
        self.rental_charge = rental_charge
        self.late_fee = late_fee
        self.status = status

    def savetoDatabase(self):
        query = """
            INSERT INTO Rentals (RentalID, UserID, TapeID, RentalDate, DueDate, ReturnDate,
                                 RentalCharge, LateFee, Status)
            VALUES (?,?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            self.rental_id,
            self.user_id,
            self.tape_id,
            self.rental_date,
            self.due_date,
            self.return_date,
            self.rental_charge,
            self.late_fee,
            self.status.value
        )
        db.execute(query, params)

    @classmethod
    def getRentalsByUserID(cls, user_id):
        query = """
            SELECT * FROM Rentals WHERE UserID = ?
        """
        data = db.execute(query, (user_id,), fetch=True)
        rentals = []
        for row in data:
            rental = cls(
                user_id=row['UserID'],
                tape_id=row['TapeID'],
                rental_date=row['RentalDate'],
                due_date=row['DueDate'],
                return_date=row['ReturnDate'],
                rental_charge=row['RentalCharge'],
                late_fee=row['LateFee'],
                status=RentalStatus(row['Status'])
            )
            rentals.append(rental)
        return rentals


class RentalDetail:
    def __init__(self, rental_id, detail_id, detail_type, detail_value, created_at):
        self.rental_id = rental_id
        self.detail_id = detail_id
        self.detail_type = detail_type
        self.detail_value = detail_value
        self.created_at = created_at

    def savetoDatabase(self):
        query = """
            INSERT INTO RentalDetails (RentalID, DetailID, DetailType, DetailValue, CreatedAt)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (
            self.rental_id,
            self.detail_id,
            self.detail_type,
            self.detail_value,
            self.created_at
        )
        db.execute(query, params)

    @classmethod
    def getDetailsByRentalID(cls, rental_id):
        query = "SELECT * FROM RentalDetails WHERE RentalID = ?"
        data = db.execute(query, (rental_id,), fetch=True)
        details = []
        for row in data:
            detail = cls(
                rental_id=row['RentalID'],
                detail_id=row['DetailID'],
                detail_type=row['DetailType'],
                detail_value=row['DetailValue'],
                created_at=row['CreatedAt']
            )
            details.append(detail)
        return details

# Helper functions to display results
def display_movies(movies):
    if not movies:
        print("No movies found.")
        return
    print("\nMovies:")
    for movie in movies:
        print(f"ID: {movie['TapeID']}, "
              f"Title: {movie['Title']}, "
              f"Supplier: {movie.get('SupplierName', 'N/A')}, "
              f"Genre: {movie.get('GenreName', 'N/A')}, "
              f"Lead Actor: {movie['LeadActor']}, "
              f"Release Year: {movie['ReleaseYear']}, "
              f"Rental Charge: ${movie['RentalCharge']:.2f}, "
              f"Available Copies: {movie['AvailableCopies']}/{movie['TotalCopies']}")

def display_rentals(rentals):
    if not rentals:
        print("No rentals found.")
        return
    print("\nYour Rentals:")
    for rental in rentals:
        print(f"Movie: {rental['Title']}, Rental Date: {rental['RentalDate']}, "
              f"Due Date: {rental['DueDate']}, Return Date: {rental.get('ReturnDate', 'Not Returned')}, "
              f"Status: {rental['Status']}, Rental Charge: ${rental['RentalCharge']:.2f}, "
              f"Late Fee: ${rental['LateFee']:.2f}")

def display_suppliers(suppliers):
    if not suppliers:
        print("No suppliers found.")
        return
    print("\nSuppliers:")
    for supplier in suppliers:
        print(f"Name: {supplier['SupplierName']}, Email: {supplier['ContactEmail']}, "
              f"Phone: {supplier['ContactPhone']}, Address: {supplier['Address']}")

