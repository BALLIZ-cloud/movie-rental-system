from db import *
from classes import *
from datetime import datetime, timedelta


def insert_admins_if_not_exists():
    admins = [
        Admin('adham@admin.com', 'Adham', 'Mamdouh', 'pass123', '1234567890', datetime.now(), datetime.now(), False),
        Admin('yassin@admin.com', 'Yassin', 'Aboelnaga', 'pass123', '1234567891', datetime.now(), datetime.now(),
              False),
        Admin('jerome@admin.com', 'Jerome', 'Nabil', 'pass123', '1234567892', datetime.now(), datetime.now(), False),
        Admin('muhannad@admin.com', 'Muhannad', 'Salah', 'pass123', '1234567893', datetime.now(), datetime.now(),
              False),
        Admin('ahmed@admin.com', 'Ahmed', 'Tamer', 'pass123', '1234567894', datetime.now(), datetime.now(), False)
    ]
    for admin in admins:
        if not Admin.getAdminByEmail(admin.email):
            admin.savetoDatabase()
            print(f"Inserted admin: {admin.email}")


def rent_movie(user, movie_id):
    """
    Process a movie rental for the user
    
    Args:
        user: User object
        movie_id: ID of movie to rent
        
    Returns:
        bool: True if rental was successful, False otherwise
    """
    next_rental_id = get_next_id("Rentals", "RentalID")
    try:
        # Verify the movie exists and is available
        query = """
            SELECT * FROM MovieTapes
            WHERE TapeID = ? AND AvailableCopies > 0
        """
        movie = execute(query, (movie_id,), fetch=True)
        
        if not movie:
            print("Movie not found or no copies available for rent.")
            return False
            
        movie = movie[0]  # Get the first (and should be only) result
        
        # Calculate rental details
        rental_date = datetime.now()
        # Default rental period is 7 days
        due_date = rental_date + timedelta(days=7)
        rental_charge = movie['RentalCharge']
        
        # Create the rental record
        user_id = user.getID()
        if not user_id:
            print("Error: Unable to retrieve user ID.")
            return False
            
        # Create rental record
        new_rental = Rental(
            rental_id = next_rental_id,
            user_id=user_id,
            tape_id=movie_id,
            rental_date=rental_date,
            due_date=due_date,
            return_date=None,  # Will be updated when returned
            rental_charge=rental_charge,
            late_fee=0.0,  # Will be calculated if returned late
            status=RentalStatus.ONGOING
        )
        
        # Save rental to database
        new_rental.savetoDatabase()
        
        # Update available copies for the movie
        update_query = """
            UPDATE MovieTapes
            SET AvailableCopies = AvailableCopies - 1
            WHERE TapeID = ?
        """
        execute(update_query, (movie_id,))
        
        # Show rental confirmation
        print("\nRental Successful!")
        print(f"Movie: {movie['Title']}")
        print(f"Rental Date: {rental_date.strftime('%Y-%m-%d')}")
        print(f"Due Date: {due_date.strftime('%Y-%m-%d')}")
        print(f"Rental Charge: ${rental_charge:.2f}")
        
        return True
        
    except Exception as e:
        print(f"Error processing rental: {e}")
        return False


def return_movie(user, rental_id):
    """
    Process a movie return
    
    Args:
        user: User object
        rental_id: ID of the rental to return
        
    Returns:
        bool: True if return was successful, False otherwise
    """
    try:
        # Verify the rental exists and belongs to the user
        query = """
            SELECT r.*, mt.TapeID, mt.Title 
            FROM Rentals r
            JOIN MovieTapes mt ON r.TapeID = mt.TapeID
            WHERE r.RentalID = ? AND r.UserID = ? AND r.Status IN (?, ?)
        """
        
        user_id = user.getID()
        params = (rental_id, user_id, RentalStatus.ONGOING.value, RentalStatus.LATE.value)
        rental = execute(query, params, fetch=True)
        
        if not rental:
            print("Rental not found or already returned.")
            return False
            
        rental = rental[0]  # Get the first (and should be only) result
        
        # Calculate late fees if applicable
        return_date = datetime.now()
        
        # Check if due_date is already a datetime object or needs to be parsed
        due_date = rental['DueDate']
        if isinstance(due_date, str):
            due_date = datetime.strptime(due_date, '%Y-%m-%d %H:%M:%S')
        
        late_fee = 0.0
        days_late = 0
        status = RentalStatus.RETURNED
        if return_date > due_date:
            # Late fee is 10% of rental charge per day late, up to 100% of rental charge
            days_late = (return_date - due_date).days
            late_fee = min(days_late * 0.1 * rental['RentalCharge'], rental['RentalCharge'])
            status = RentalStatus.LATE
        
        # Update the rental record
        update_query = """
            UPDATE Rentals
            SET ReturnDate = ?, LateFee = ?, Status = ?
            WHERE RentalID = ?
        """
        update_params = (return_date, late_fee, status.value, rental_id)
        execute(update_query, update_params)
        
        # Update available copies for the movie
        update_movie_query = """
            UPDATE MovieTapes
            SET AvailableCopies = AvailableCopies + 1
            WHERE TapeID = ?
        """
        execute(update_movie_query, (rental['TapeID'],))
        
        # Show return confirmation
        print("\nReturn Successful!")
        print(f"Movie: {rental['Title']}")
        print(f"Return Date: {return_date.strftime('%Y-%m-%d')}")
        print(f"Late Fee: ${late_fee:.2f}")
        if late_fee > 0:
            print(f"Status: {status.value} - {days_late} days late")
        else:
            print(f"Status: {status.value}")
        
        return True
        
    except Exception as e:
        print(f"Error processing return: {e}")
        return False


def userMenu(user):
    while True:
        print(f"\nWelcome, {user.first_name}!")
        print("1. Search movies")
        print("2. Check previous rentals' status")
        print("3. Return a movie")
        print("4. Log Out")
        choice = input("Choose an option: ")
        
        if choice == '1':
            print("\nSearch by:")
            print("1. Movie name")
            print("2. Lead actor")
            print("3. Release Year")
            print("4. Genre")
            print("5. Back")
            search_choice = input("Choose an option: ")
            if search_choice not in ['1', '2', '3', '4', '5']:
                print("Invalid option. Please try again.")
                continue
            if search_choice == '5':
                continue
                
            query_types = {
                '1': "movie name",
                '2': "name of the actor",
                '3': "year of release",
                '4': "genre"
            }
            query = input(f"Enter the {query_types[search_choice]}: ")
            results = user.search(query)
            display_movies(results)
            
            if not results:
                continue
                
            print("\n1. Rent a movie")
            print("2. Back")
            choice = input("Choose an option: ")
            
            if choice == '1':
                movie_id = input("Enter movie ID to rent: ")
                rent_movie(user, movie_id)
            
        elif choice == '2':
            rentals = user.checkRentals()
            display_rentals(rentals)
            
        elif choice == '3':
            # Return a movie process
            rentals = user.checkRentals()
            
            # Filter only active rentals
            active_rentals = [r for r in rentals if r['Status'] in ('Active', 'Overdue')]
            
            if not active_rentals:
                print("You don't have any active rentals to return.")
                continue
                
            print("\nYour Active Rentals:")
            for rental in active_rentals:
                print(f"ID: {rental['RentalID']}, Movie: {rental['Title']}, Due Date: {rental['DueDate']}")
                
            rental_id = input("\nEnter rental ID to return (or 0 to cancel): ")
            if rental_id == '0':
                continue
                
            return_movie(user, rental_id)
            
        elif choice == '4':
            user.is_active = False
            print("Logged out.")
            break
            
        else:
            print("Invalid option. Please try again.")


def adminMenu(admin):
    while True:
        print(f"\nWelcome, {admin.first_name}!")
        print("1. Manage Suppliers")
        print("2. Manage movie inventory")
        print("3. View all rentals")
        print("4. Log Out")
        choice = input("Choose an option: ")
        
        if choice == '1':
            admin.manageSuppliers()
            
        elif choice == '2':
            admin.manageMovieInventory()
            
        elif choice == '3':
            # View all rentals
            print("\nAll Rentals:")
            query = """
                SELECT r.*, u.FirstName, u.LastName, mt.Title
                FROM Rentals r
                JOIN Users u ON r.UserID = u.UserID
                JOIN MovieTapes mt ON r.TapeID = mt.TapeID
                ORDER BY r.RentalDate DESC
            """
            rentals = execute(query, fetch=True)
            
            if not rentals:
                print("No rentals found.")
                continue
                
            for rental in rentals:
                print(f"ID: {rental['RentalID']}, "
                      f"User: {rental['FirstName']} {rental['LastName']}, "
                      f"Movie: {rental['Title']}, "
                      f"Rental Date: {rental['RentalDate']}, "
                      f"Due Date: {rental['DueDate']}, "
                      f"Status: {rental['Status']}")
                      
        elif choice == '4':
            admin.is_active = False
            print("Logged out.")
            break
            
        else:
            print("Invalid option. Please try again.")


def get_next_id(table, id_column):
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(f"SELECT ISNULL(MAX({id_column}), 0) + 1 FROM {table}")
        next_id = cursor.fetchone()[0]
        conn.close()
        return next_id
    except Exception as e:
        print(f"Error getting next ID: {e}")
        return 1  # Default to 1 if there's an error


def signUp():
    print("\n=== Sign Up ===")
    email = input("Enter email: ")
    if any(u.email == email for u in User.getUsers()):
        print("Email already registered. Please log in.")
        return None

    try:
        user_id = get_next_id("Users", "UserID")
        first_name = input("Enter first name: ")
        last_name = input("Enter last name: ")
        password = input("Enter password: ")
        phone_number = input("Enter phone number: ")
        residence_address = input("Enter residence address: ")
        business_address = input("Enter business address: ")
        credit_card_number = input("Enter credit card number: ")
        billing_address = input("Enter billing address: ")
        created_at = updated_at = datetime.now()

        user = User(
            email, first_name, last_name, password, phone_number,
            residence_address, business_address, credit_card_number,
            billing_address, created_at, updated_at, False, user_id
        )
        user.savetoDatabase()
        print(f"Sign up successful! Welcome, {first_name}.")
        return user
    except Exception as e:
        print(f"Error during sign up: {e}")
        return None


def logIn():
    print("\n=== Login ===")
    email = input("Enter email: ")
    password = input("Enter password: ")

    # Check admin
    admin = Admin.getAdminByEmail(email)
    if admin and admin.password == password:
        print(f"Admin login successful! Welcome, {admin.first_name}.")
        admin.is_active = True
        return admin

    # Check user
    for user in User.getUsers():
        if user.email == email and user.password == password:
            print(f"User login successful! Welcome, {user.first_name}.")
            user.is_active = True
            return user

    print("Login failed. Invalid email or password.")
    return None


def authMenu():
    print("Welcome to the Movie Rental Store")
    while True:
        print("\n1. Sign Up")
        print("2. Login")
        print("3. Exit")
        choice = input("Choose an option: ")
        if choice == '1':
            user = signUp()
            if user:
                userMenu(user)
        elif choice == '2':
            entity = logIn()
            if isinstance(entity, Admin):
                adminMenu(entity)
            elif isinstance(entity, User):
                userMenu(entity)
        elif choice == '3':
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    try:
        insert_admins_if_not_exists()
        authMenu()
    except Exception as e:
        print(f"An error occurred: {e}")