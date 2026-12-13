# MySQL Day 2 -- 20 Practical Queries for Day-to-Day Operations

This hands-on sheet covers common MySQL tasks: creating databases and
tables, inserting records, reading data, updating records, deleting
records, and checking table structure.

> **Practice tip:** Run the queries in order. The examples use a
> database named `prashant` and a table named `tutorials_tbl`.

## 1. Create a database

``` sql
CREATE DATABASE firstdb;
```

Creates a new database named `firstdb`.

## 2. Display all databases

``` sql
SHOW DATABASES;
```

Lists the databases available on the MySQL server.

## 3. Create another database

``` sql
CREATE DATABASE prashant;
```

Creates a database named `prashant`.

## 4. Select a database

``` sql
USE prashant;
```

Makes `prashant` the active database for the following commands.

## 5. Create a table

``` sql
CREATE TABLE tutorials_tbl (
    tutorial_id INT NOT NULL AUTO_INCREMENT,
    tutorial_title VARCHAR(100) NOT NULL,
    tutorial_author VARCHAR(40) NOT NULL,
    submission_date DATE,
    PRIMARY KEY (tutorial_id)
);
```

Creates a table with an auto-incrementing primary key.

## 6. Display tables in the selected database

``` sql
SHOW TABLES;
```

Lists all tables in the currently selected database.

## 7. Check a table's structure

``` sql
DESCRIBE tutorials_tbl;
```

Displays column names, data types, keys, and other column properties.

## 8. Insert one record

``` sql
INSERT INTO tutorials_tbl
    (tutorial_title, tutorial_author, submission_date)
VALUES
    ('MySQL Basics', 'Prashant', '2026-12-13');
```

Adds one tutorial. The `tutorial_id` is generated automatically.

## 9. Insert multiple records

``` sql
INSERT INTO tutorials_tbl
    (tutorial_title, tutorial_author, submission_date)
VALUES
    ('AWS RDS', 'Vikas', '2026-12-13'),
    ('Docker Basics', 'Amit', '2026-12-12'),
    ('Linux Commands', 'Neha', '2026-12-11');
```

Adds multiple rows with one query.

## 10. Display all records

``` sql
SELECT * FROM tutorials_tbl;
```

Returns every column and row from the table.

## 11. Display selected columns

``` sql
SELECT tutorial_title, tutorial_author
FROM tutorials_tbl;
```

Returns only the columns you need.

## 12. Filter records using WHERE

``` sql
SELECT *
FROM tutorials_tbl
WHERE tutorial_author = 'Vikas';
```

Returns only records where the author is `Vikas`.

## 13. Sort records

``` sql
SELECT *
FROM tutorials_tbl
ORDER BY submission_date DESC;
```

Sorts records by submission date, newest first. Use `ASC` for ascending
order.

## 14. Limit the number of records

``` sql
SELECT *
FROM tutorials_tbl
LIMIT 2;
```

Returns only the first two rows from the result.

## 15. Update an existing record

``` sql
UPDATE tutorials_tbl
SET tutorial_title = 'AWS RDS Fundamentals'
WHERE tutorial_id = 2;
```

Updates the title for the row with ID `2`.

**Important:** Always use a suitable `WHERE` condition when updating
specific rows. Without it, every row can be updated.

## 16. Delete a specific record

``` sql
DELETE FROM tutorials_tbl
WHERE tutorial_id = 3;
```

Deletes the row with ID `3`.

**Important:** Check the `WHERE` condition before running a `DELETE`
query. Without it, all rows can be deleted.

## 17. Count records

``` sql
SELECT COUNT(*) AS total_tutorials
FROM tutorials_tbl;
```

Returns the total number of records in the table.

## 18. Search using LIKE

``` sql
SELECT *
FROM tutorials_tbl
WHERE tutorial_title LIKE '%AWS%';
```

Finds titles containing the word `AWS`. `%` matches any number of
characters.

## 19. Add a new column

``` sql
ALTER TABLE tutorials_tbl
ADD tutorial_status VARCHAR(20) DEFAULT 'Pending';
```

Adds a `tutorial_status` column. Existing rows receive the default
value.

## 20. Drop a table

``` sql
DROP TABLE tutorials_tbl;
```

Permanently removes the table and its data.

**Warning:** `DROP TABLE` is destructive. Make sure you have selected
the correct database and table before running it.

------------------------------------------------------------------------

## Quick revision: useful MySQL commands

  Command                       Purpose
  ----------------------------- ------------------------
  `SHOW DATABASES;`             List databases
  `USE database_name;`          Select a database
  `SHOW TABLES;`                List tables
  `DESCRIBE table_name;`        View table structure
  `SELECT * FROM table_name;`   Read all rows
  `INSERT INTO`                 Add records
  `UPDATE`                      Modify records
  `DELETE FROM`                 Delete records
  `ALTER TABLE`                 Change table structure
  `DROP TABLE`                  Remove a table

## Practice tasks

1.  Create a database named `companydb`.
2.  Create an `employees` table with `employee_id`, `employee_name`,
    `department`, and `salary`.
3.  Insert at least five employee records.
4.  Display employees from the `DevOps` department.
5.  Sort employees by salary from highest to lowest.
6.  Update one employee's salary using their `employee_id`.
7.  Delete one test record using its `employee_id`.
8.  Count the total number of employees.

**Safety reminder:** Practise destructive commands such as `DELETE` and
`DROP` only in a test database. Take a backup before making changes to
important data.
