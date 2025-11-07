Create database MovieRentalSystem

CREATE TABLE Admin (
    AdminID INT PRIMARY KEY,
    Email VARCHAR(255) UNIQUE,
    FirstName VARCHAR(100),
    LastName VARCHAR(100),
    Password VARCHAR(255),
    PhoneNumber VARCHAR(20),
    CreatedAt DATETIME,
    UpdatedAt DATETIME,
    IsActive BIT
);

CREATE TABLE Suppliers (
    SupplierID INT PRIMARY KEY,
    SupplierName VARCHAR(255),
    ContactEmail VARCHAR(255),
    ContactPhone VARCHAR(20),
    Address VARCHAR(255),
    AdminID INT,
    FOREIGN KEY (AdminID) REFERENCES Admin(AdminID)
);

CREATE TABLE Genres (
    GenreID INT PRIMARY KEY,
    GenreName VARCHAR(100) UNIQUE,
    Description TEXT
);

CREATE TABLE Users (
    UserID INT PRIMARY KEY,
    Email VARCHAR(255) UNIQUE,
    FirstName VARCHAR(100),
    LastName VARCHAR(100),
    Password VARCHAR(255),
    PhoneNumber VARCHAR(20),
    ResidenceAddress VARCHAR(255),
    BusinessAddress VARCHAR(255),
    CreditCardNumber VARCHAR(255), -- Encrypted externally
    BillingAddress VARCHAR(255),
    CreatedAt DATETIME,
    UpdatedAt DATETIME,
    IsActive BIT
);

CREATE TABLE MovieTapes (
    TapeID INT PRIMARY KEY,
    Title VARCHAR(255),
    RentalCharge DECIMAL(10,2),
    SupplierID INT,
    GenreID INT,
    LeadActor VARCHAR(255),
    ReleaseYear INT,
    TotalCopies INT,
    AvailableCopies INT,
    CreatedAt DATETIME,
    UpdatedAt DATETIME,
    FOREIGN KEY (SupplierID) REFERENCES Suppliers(SupplierID),
    FOREIGN KEY (GenreID) REFERENCES Genres(GenreID)
);

CREATE TABLE Rentals (
    RentalID INT PRIMARY KEY,
    UserID INT,
    TapeID INT,
    RentalDate DATETIME,
    DueDate DATETIME,
    ReturnDate DATETIME,
    RentalCharge DECIMAL(10,2),
    LateFee DECIMAL(10,2),
    Status VARCHAR(20) CHECK (Status IN ('Active', 'Returned', 'Overdue')),
    FOREIGN KEY (UserID) REFERENCES Users(UserID),
    FOREIGN KEY (TapeID) REFERENCES MovieTapes(TapeID)
);

CREATE TABLE RentalDetails (
    RentalID INT,
    DetailID INT,
    DetailType VARCHAR(100),
    DetailValue TEXT,
    CreatedAt DATETIME,
    PRIMARY KEY (RentalID, DetailID),
    FOREIGN KEY (RentalID) REFERENCES Rentals(RentalID)
);