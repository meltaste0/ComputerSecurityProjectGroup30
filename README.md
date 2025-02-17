# ComputerSecurityProjectGroup30

## To use the database:
In the command prompt as administrator, run:
1) cd path/to/project
2) mysql -u root -p LogInSignUpApp < database_backup.sql

*If the second line doesnt work work:*
1) cd path/to/project
2) mysql -u root -p -e "CREATE DATABASE LogInSignUpApp;"
3) mysql -u root -p LogInSignUpApp < database_backup.sql 

 After finishing this create your own .env file (in no folder) and make sure it looks like this: \
`SECRET_KEY=16832873hjdfkkf
DATABASE_URL=mysql+pymysql://root:TheirMySQLPassword@localhost/LogInSignUpApp` \
The secret key must be a random string. \
In the database URL replace root with your own username, and TheirMySQLPassword with your own passowrd.

**Finally**
- Run `flask db init` to initialize the migration folder (if it's not already there and also if it is the first time setting the database and the migration folder exists delete it first and then run these commands).
- Run `flask db migrate` to create the migration scripts.
- Run `flask db upgrade` to apply the migrations and set up the database schema.


**How This Works Internally** 
- Mysqldump exports the database as plain SQL commands (like CREATE TABLE, INSERT INTO).
- The exported .sql file contains all database information.
- When the file is imported, MySQL executes the SQL statements to recreate the database.

 ## Dependency Download
 Just run 
 `pip install -r requirements.txt
`