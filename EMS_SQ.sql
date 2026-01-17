-- Create database
CREATE DATABASE IF NOT EXISTS EmployeeManagementSystem;
USE EmployeeManagementSystem;

-- Create employees table
CREATE TABLE IF NOT EXISTS empdata (
    Id VARCHAR(20) PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Email_Id VARCHAR(100) UNIQUE NOT NULL,
    Phone_no VARCHAR(15) UNIQUE NOT NULL,
    Address TEXT,
    Post VARCHAR(50),
    Salary DECIMAL(10, 2),
    Joining_Date DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_name (Name),
    INDEX idx_post (Post)
);

-- Sample data (optional)
INSERT INTO empdata (Id, Name, Email_Id, Phone_no, Address, Post, Salary) 
VALUES 
('EMP001', 'John Doe', 'john.doe@company.com', '9876543210', '123 Main St, City', 'Manager', 75000.00),
('EMP002', 'Jane Smith', 'jane.smith@company.com', '9876543211', '456 Oak Ave, Town', 'Developer', 60000.00);

SELECT*FROM empdata;
