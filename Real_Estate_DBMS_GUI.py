import sys
import mysql.connector
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QLabel, 
                             QWidget, QPushButton, QListWidget, QMessageBox, QTableWidget, 
                             QTableWidgetItem, QLineEdit, QFormLayout, QDialog, QHeaderView,
                             QScrollArea, QDialogButtonBox, QListWidgetItem, QAbstractItemView)

class InsertDataDialog(QDialog):
    def __init__(self, table_name, columns, parent=None):
        super().__init__(parent)

        # Insert Data Window Setup
        self.setWindowTitle(f"Insert Data Into {table_name}")
        self.setGeometry(300, 300, 400, 500)

        main_layout = QVBoxLayout()

        # Adding scrolling functionality for tables with many columns
        scroll_area = QScrollArea()
        scroll_content = QWidget()
        form_layout = QFormLayout(scroll_content)

        scroll_area.setWidget(scroll_content)   
        scroll_area.setWidgetResizable(True)
        main_layout.addWidget(scroll_area)

        # Dynamically create input fields for each column
        self.input_fields = {}

        for column in columns:
            if 'auto_increment' in column.lower():
                continue

            input_field = QLineEdit()
            form_layout.addRow(column, input_field)
            self.input_fields[column] = input_field

         # Ok and Cancel Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        main_layout.addWidget(button_box)

        self.setLayout(main_layout)
    
    # Collect the input data
    def get_input_data(self):
        return {
            column: field.text()
            for column, field in self.input_fields.items()
            if field.text().strip()
        }
    
class UpdateDataDialog(QDialog):
    def __init__(self, table_name, columns, current_data, parent=None):
        super().__init__(parent)

        # Update Data Window Setup
        self.setWindowTitle(f"Update Data in {table_name}")
        self.setGeometry(300, 300, 400, 500)

        main_layout = QVBoxLayout()

        scroll_area = QScrollArea()
        scroll_content = QWidget()
        form_layout = QFormLayout(scroll_content)

        self.input_fields = {}

        for column in columns:
            input_field = QLineEdit()
            
            # Always populate with current data
            if column in current_data:
                input_field.setText(str(current_data[column]))
            
            form_layout.addRow(column, input_field)
            self.input_fields[column] = input_field
        
        scroll_area.setWidget(scroll_content)
        scroll_area.setWidgetResizable(True)
        main_layout.addWidget(scroll_area)

        # Ok and Cancel Button
        button_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        main_layout.addWidget(button_box)

        self.setLayout(main_layout)
    
    def get_input_data(self):
        return {
            column: field.text()
            for column, field in self.input_fields.items()
        }

class DatabaseConfigDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        # Database Connection Window Setup
        self.setWindowTitle("Database Connection")
        self.setGeometry(300, 300, 300, 200)
        
        layout = QFormLayout()
        
        # Input fields for Database Connection
        self.host_input = QLineEdit()
        self.host_input.setText("localhost")
        layout.addRow("Host:", self.host_input)
        
        self.user_input = QLineEdit()
        layout.addRow("User:", self.user_input)
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addRow("Password:", self.password_input)
        
        self.database_input = QLineEdit()
        layout.addRow("Database:", self.database_input)
        
        # Connection and Cancel Buttons
        btn_layout = QHBoxLayout()
        connect_btn = QPushButton("Connect")
        connect_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(connect_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)
        
        self.setLayout(layout)



class MySQLDatabaseApp(QMainWindow):
    def __init__(self):
        super().__init__()

        # Main Window Setup
        self.setWindowTitle("MySQL Database Management")
        self.setGeometry(100, 100, 1000, 700)

        # Prompt Database Connection
        config_dialog = DatabaseConfigDialog(self)
        if config_dialog.exec_() == QDialog.Accepted:
            self.db_config = {
                'host': config_dialog.host_input.text(),
                'user': config_dialog.user_input.text(),
                'password': config_dialog.password_input.text(),
                'database': config_dialog.database_input.text()
            }
        else:
            QMessageBox.warning(self, "Error", "Database connection cancelled.")
            sys.exit()

        # Main Layout Setup
        main_widget = QWidget()
        main_layout = QHBoxLayout()
        left_layout = QVBoxLayout()
        
        # Create Tables Button
        self.create_tables_btn = QPushButton("Create Tables")
        self.create_tables_btn.clicked.connect(self.create_tables)
        left_layout.addWidget(self.create_tables_btn)
        
        # Refresh Tables Button
        self.refresh_tables_btn = QPushButton("Refresh Tables")
        self.refresh_tables_btn.clicked.connect(self.list_tables)
        left_layout.addWidget(self.refresh_tables_btn)

        # Insert Data Button
        self.insert_data_btn = QPushButton("Insert Data")
        self.insert_data_btn.clicked.connect(self.open_insert_data_dialog)
        self.insert_data_btn.setEnabled(False) # Have it disabled for now
        left_layout.addWidget(self.insert_data_btn)

        # Drop Table Button
        self.drop_table_btn = QPushButton("Drop Table")
        self.drop_table_btn.clicked.connect(self.drop_table)
        self.drop_table_btn.setEnabled(False) # Have it disabled for now
        left_layout.addWidget(self.drop_table_btn)
        
        # Update Data Button
        self.update_data_btn = QPushButton("Update Data")
        self.update_data_btn.clicked.connect(self.open_update_data_dialog)
        self.update_data_btn.setEnabled(False)  # Have it disabled for now
        left_layout.addWidget(self.update_data_btn)

        # Delete Record Button
        self.delete_record_btn = QPushButton("Delete Record")
        self.delete_record_btn.clicked.connect(self.delete_selected_record)
        self.delete_record_btn.setEnabled(False) # Have it disabled for now
        left_layout.addWidget(self.delete_record_btn)

        # Search functionality
        self.query_layout = QVBoxLayout()
        self.query_label = QLabel("Enter SQL Query:")
        self.query_input = QLineEdit()
        self.query_input.setPlaceholderText("SELECT * FROM table_name WHERE condition")
        self.execute_query_btn = QPushButton("Execute Query")
        self.execute_query_btn.clicked.connect(self.execute_custom_query)

        self.query_layout.addWidget(self.query_label)
        self.query_layout.addWidget(self.query_input)
        self.query_layout.addWidget(self.execute_query_btn)

        # Add this layout to your left_layout
        left_layout.addLayout(self.query_layout)

        # Show tables in database
        self.table_list = QListWidget()
        self.table_list.itemClicked.connect(self.show_table_contents)
        left_layout.addWidget(self.table_list)

        # Display Tables Area
        self.table_contents = QTableWidget()
        self.table_contents.horizontalHeader().setStretchLastSection(True)
        self.table_contents.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        main_layout.addLayout(left_layout, 1)
        main_layout.addWidget(self.table_contents, 2)
        
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

        # Queries to Create Tables
        self.table_queries = [
            """
            CREATE TABLE IF NOT EXISTS emails (
                EmailID int NOT NULL PRIMARY KEY,
                Email VARCHAR(100) NOT NULL UNIQUE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS addresses (
                AddressID int NOT NULL PRIMARY KEY,
                Address VARCHAR(250) NOT NULL UNIQUE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS agents (
                AgentID int NOT NULL PRIMARY KEY,
                FirstName VARCHAR(100) NOT NULL,
                LastName VARCHAR(100) NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS agents_emails (
                EmailID int NOT NULL,
                AgentID int NOT NULL,
                FOREIGN KEY (EmailID) REFERENCES emails(EmailID),
                FOREIGN KEY(AgentID) REFERENCES agents(AgentID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS clients (
                ClientID int NOT NULL PRIMARY KEY,
                FirstName VARCHAR(100) NOT NULL,
                LastName VARCHAR(100) NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS clients_emails (
                EmailID int NOT NULL,
                ClientID int NOT NULL,
                FOREIGN KEY (EmailID) REFERENCES emails(EmailID),
                FOREIGN KEY (ClientID) REFERENCES clients(ClientID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS sellers (
                SellerID int NOT NULL PRIMARY KEY,
                FirstName VARCHAR(100) NOT NULL,
                LastName VARCHAR(100) NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS sellers_emails (
                EmailID int NOT NULL,
                SellerID int NOT NULL,
                FOREIGN KEY (EmailID) REFERENCES emails(EmailID),
                FOREIGN KEY (SellerID) REFERENCES sellers(SellerID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS properties_for_sale (
                PropertyForSaleID int NOT NULL PRIMARY KEY,
                ListingPrice decimal(14, 2) NOT NULL DEFAULT 0.00 CHECK (ListingPrice >= 0.00),
                ClientID int NOT NULL,
                SellerID int NOT NULL,
                FOREIGN KEY (ClientID) REFERENCES clients(ClientID),
                FOREIGN KEY (SellerID) REFERENCES sellers(SellerID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS properties_for_sale_addresses (
                AddressID int NOT NULL,
                PropertyForSaleID int NOT NULL,
                FOREIGN KEY (AddressID) REFERENCES addresses(AddressID),
                FOREIGN KEY (PropertyForSaleID) REFERENCES properties_for_sale(PropertyForSaleID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS contractors (
                ContractorID int NOT NULL PRIMARY KEY,
                FirstName VARCHAR(100) NOT NULL,
                LastName VARCHAR(100) NOT NULL,
                Service VARCHAR(100) NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS contractors_emails (
                EmailID int NOT NULL,
                ContractorID int NOT NULL,
                FOREIGN KEY (EmailID) REFERENCES emails(EmailID),
                FOREIGN KEY (ContractorID) REFERENCES contractors(ContractorID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS contractors_addresses (
                AddressID int NOT NULL,
                ContractorID int NOT NULL,
                FOREIGN KEY (AddressID) REFERENCES addresses(AddressID),
                FOREIGN KEY (ContractorID) REFERENCES contractors(ContractorID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS properties (
                PropertyID int NOT NULL PRIMARY KEY,
                Size float NOT NULL,
                CurrentStatus VARCHAR(100) NOT NULL,
                MarketValue decimal(14,2) NOT NULL DEFAULT 0.00 CHECK (MarketValue >= 0.00),
                PurchasePrice decimal(14,2) NOT NULL DEFAULT 0.00 CHECK (PurchasePrice >= 0.00),
                Appreciation float NOT NULL,
                YearBuilt int NOT NULL,
                UnitCount int NOT NULL,
                AddressID int NOT NULL,
                FOREIGN KEY (AddressID) REFERENCES addresses(AddressID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS development_projects (
                ProjectID int NOT NULL PRIMARY KEY,
                StartDate date NOT NULL,
                CompletionDate date NOT NULL,
                Cost decimal(14,2) NOT NULL DEFAULT 0.00 CHECK (Cost >= 0.00),
                PropertyID int NOT NULL,
                ContractorID int NOT NULL,
                FOREIGN KEY (PropertyID) REFERENCES properties(PropertyID),
                FOREIGN KEY (ContractorID) REFERENCES contractors(ContractorID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS maintenance_requests (
                MaintenanceID int NOT NULL PRIMARY KEY,
                ClientID int NOT NULL,
                ContractorID int NOT NULL,
                RepairType VARCHAR(250) NOT NULL,
                RequestDate date NOT NULL,
                ServiceDate date NOT NULL,
                Cost decimal(14,2) NOT NULL DEFAULT 0.00 CHECK (Cost >= 0.00),
                FOREIGN KEY (ClientID) REFERENCES clients(ClientID),
                FOREIGN KEY (ContractorID) REFERENCES contractors(ContractorID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS property_sales_purchases (
                ListingID int NOT NULL PRIMARY KEY,
                TransactionPrice decimal(14,2) NOT NULL DEFAULT 0.00 CHECK (TransactionPrice >= 0.00),
                TransactionDate date NOT NULL,
                AgentID int NOT NULL,
                ClientID int NOT NULL,
                PropertyID int NOT NULL,
                FOREIGN KEY (AgentID) REFERENCES agents(AgentID),
                FOREIGN KEY (ClientID) REFERENCES clients(ClientID),
                FOREIGN KEY (PropertyID) REFERENCES properties(PropertyID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS units (
                UnitID int NOT NULL PRIMARY KEY,
                UnitNum int NOT NULL,
                PropertyID int NOT NULL,
                ClientID int NOT NULL,
                FOREIGN KEY (PropertyID) REFERENCES properties(PropertyID),
                FOREIGN KEY (ClientID) REFERENCES clients(ClientID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS agreements (
                AgreementID int NOT NULL PRIMARY KEY,
                UnitID int NOT NULL,
                ClientID int NOT NULL,
                AgentID int NOT NULL,
                AgreementDate date NOT NULL,
                FOREIGN KEY (UnitID) REFERENCES units(UnitID),
                FOREIGN KEY (ClientID) REFERENCES clients(ClientID),
                FOREIGN KEY (AgentID) REFERENCES agents(AgentID)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS transactions (
                TransactionID int NOT NULL PRIMARY KEY,
                AgreementID int NOT NULL,
                Amount decimal(14,2) NOT NULL DEFAULT 0.00 CHECK (Amount >= 0.00),
                TransactionDate date NOT NULL,
                FOREIGN KEY (AgreementID) REFERENCES agreements(AgreementID)
            )
            """
        ]

        self.list_tables()

    # Connect to Database
    def create_connection(self):
        try:
            connection = mysql.connector.connect(**self.db_config)
            return connection
        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Connection Error", str(err))
            return None


    def create_tables(self):
        connection = self.create_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                # Execute each CREATE TABLE query
                for query in self.table_queries:
                    cursor.execute(query)
                
                # Commit changes
                connection.commit()
                QMessageBox.information(self, "Success", "Tables created successfully!")
                
                # Refresh tables
                self.list_tables()
            except mysql.connector.Error as err:
                QMessageBox.critical(self, "Table Creation Error", str(err))
            finally:
                cursor.close()
                connection.close()

    def list_tables(self):
        connection = self.create_connection()
        if connection:
            try:
                cursor = connection.cursor()
                # Get list of tables in database
                cursor.execute("SHOW TABLES")
                tables = [table[0] for table in cursor.fetchall()]
                
                self.table_list.clear()
                self.table_list.addItems(tables)
            except mysql.connector.Error as err:
                QMessageBox.critical(self, "Error Listing Tables", str(err))
            finally:
                cursor.close()
                connection.close()

    def show_table_contents(self, item):
        self.current_table_name = item.text() # Store the table name
        connection = self.create_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                
                # Get table columns
                cursor.execute(f"DESCRIBE {self.current_table_name}")
                self.current_table_columns = [column['Field'] for column in cursor.fetchall()]
                
                # Display all tables ordered by the primary key (first column)
                first_column = self.current_table_columns[0]
                cursor.execute(f"SELECT * FROM {self.current_table_name} ORDER BY {first_column}")
                rows = cursor.fetchall()
                
                self.table_contents.clear()
                self.table_contents.setColumnCount(len(self.current_table_columns))
                
                # Table Header
                header = self.table_contents.horizontalHeader()
                header.setDefaultSectionSize(150)
                header.setMinimumSectionSize(100)
                
                # Column Headers
                for col_idx, col_name in enumerate(self.current_table_columns):
                    header_item = QTableWidgetItem(col_name)
                    header_item.setTextAlignment(Qt.AlignCenter)
                    self.table_contents.setHorizontalHeaderItem(col_idx, header_item)
                
                self.table_contents.setRowCount(len(rows))
                
                for row_idx, row_data in enumerate(rows):
                    for col_idx, col_name in enumerate(self.current_table_columns):
                        cell_data = row_data[col_name]
                        item = QTableWidgetItem(str(cell_data) if cell_data is not None else '')
                        item.setTextAlignment(Qt.AlignCenter)
                        item.setFlags(item.flags() & ~Qt.ItemIsEditable) # Prevent user from editing table directly
                        self.table_contents.setItem(row_idx, col_idx, item)
                
                self.table_contents.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn) # Horizontal Scrolling
                
                # Enable Insert and Drop buttons after table is selected
                self.insert_data_btn.setEnabled(True)
                self.drop_table_btn.setEnabled(True)
                self.update_data_btn.setEnabled(True)
                self.delete_record_btn.setEnabled(True)

                self.table_contents.setSelectionBehavior(QAbstractItemView.SelectRows)
                self.table_contents.setSelectionMode(QAbstractItemView.SingleSelection)
                
            except mysql.connector.Error as err:
                QMessageBox.critical(self, "Error Showing Table Contents", str(err))
            finally:
                cursor.close()
                connection.close()

    def open_insert_data_dialog(self):
        if not self.current_table_name:
            QMessageBox.warning(self, "Error", "Please select a table first")
            return
        
        # Show Insert Data Dialog
        insert_dialog = InsertDataDialog(
            self.current_table_name, 
            self.current_table_columns
        )
        
        if insert_dialog.exec_() == QDialog.Accepted:
            input_data = insert_dialog.get_input_data()
            self.insert_data(input_data)

    def insert_data(self, data):
        connection = self.create_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                # Make INSERT INTO query
                columns = ', '.join(data.keys())
                placeholders = ', '.join(['%s'] * len(data))
                query = f"INSERT INTO {self.current_table_name} ({columns}) VALUES ({placeholders})"
                
                cursor.execute(query, list(data.values()))
                connection.commit()
                
                QMessageBox.information(self, "Success", "Data inserted successfully!")
                
                self.show_table_contents(QListWidgetItem(self.current_table_name))
                
            except mysql.connector.Error as err:
                QMessageBox.critical(self, "Insert Error", str(err))
            finally:
                cursor.close()
                connection.close()
    
    def drop_table(self):
        # Check if table is selected
        selected_items = self.table_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Error", "Please select a table to drop.")
            return
        
        table_name = selected_items[0].text()
        
        # Confirm Drop Table
        confirm = QMessageBox.question(
            self, 
            "Confirm Drop Table", 
            f"Are you sure you want to drop the table '{table_name}'?\n\nThis action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        # Drop table if confirmed
        if confirm == QMessageBox.Yes:
            connection = self.create_connection()
            if connection:
                try:
                    cursor = connection.cursor()
                    
                    query = f"DROP TABLE IF EXISTS {table_name}"
                    cursor.execute(query)
                    connection.commit()
                    
                    self.list_tables()
                    
                    self.table_contents.clear()
                    self.table_contents.setColumnCount(0)
                    self.table_contents.setRowCount(0)
                    
                    self.insert_data_btn.setEnabled(False)
                    self.drop_table_btn.setEnabled(False)
                    
                    QMessageBox.information(
                        self, 
                        "Table Dropped", 
                        f"Table '{table_name}' has been successfully dropped."
                    )
                
                except mysql.connector.Error as err:
                    QMessageBox.critical(
                        self, 
                        "Drop Table Error", 
                        f"Error dropping table '{table_name}':\n\n{err}"
                    )
                finally:
                    cursor.close()
                    connection.close()
    
    def open_update_data_dialog(self):
        if not self.current_table_name:
            QMessageBox.warning(self, "Error", "Please select a table first")
            return
        
        # Get the currently selected row
        selected_rows = self.table_contents.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Error", "Please select a row to update")
            return
        
        # Get the selected row index
        row_index = selected_rows[0].row()
        
        # Create update dialog
        update_dialog = UpdateDataDialog(
            self.current_table_name, 
            self.current_table_columns,
            self.get_current_row_data(row_index)
        )
        
        if update_dialog.exec_() == QDialog.Accepted:
            # Get updated input data
            input_data = update_dialog.get_input_data()
            
            # Perform update
            self.update_data(input_data)
    
    def get_current_row_data(self, row_index):
        row_data = {}
        for col in range(self.table_contents.columnCount()):
            column_name = self.table_contents.horizontalHeaderItem(col).text()
            cell_item = self.table_contents.item(row_index, col)
            row_data[column_name] = cell_item.text() if cell_item else ''
        return row_data

    def update_data(self, data):
        connection = self.create_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                # Store the primary key (first column)
                primary_key_column = self.current_table_columns[0]
                
                # Check if primary key value is present
                if primary_key_column not in data:
                    QMessageBox.critical(self, "Update Error", f"Primary key column {primary_key_column} is missing")
                    return
                
                primary_key_value = data[primary_key_column]
                
                # Remove primary key from update fields
                update_data = {k: v for k, v in data.items() if k != primary_key_column and v.strip()}
                
                if not update_data:
                    QMessageBox.warning(self, "Update Warning", "No fields to update")
                    return
                
                # Make UPDATE query
                set_clause = ', '.join([f"{col} = %s" for col in update_data.keys()])
                query = f"UPDATE {self.current_table_name} SET {set_clause} WHERE {primary_key_column} = %s"
                
                values = list(update_data.values()) + [primary_key_value]
                
                cursor.execute(query, values)
                connection.commit()
                
                QMessageBox.information(self, "Success", "Data updated successfully!")
                
                self.show_table_contents(QListWidgetItem(self.current_table_name))
                
            except mysql.connector.Error as err:
                QMessageBox.critical(self, "Update Error", str(err))
            except Exception as e:
                QMessageBox.critical(self, "Unexpected Error", str(e))
            finally:
                if connection:
                    cursor.close()
                    connection.close()
    
    def delete_selected_record(self):
        if not self.current_table_name:
            QMessageBox.warning(self, "Error", "Please select a table first")
            return
        
        # Get the currently selected row
        selected_rows = self.table_contents.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Error", "Please select a row to delete")
            return
        
        # Get the selected row index
        row_index = selected_rows[0].row()
        
        # Get the primary key (first column) value of the selected row
        primary_key_column = self.current_table_columns[0]
        primary_key_value = self.table_contents.item(row_index, 0).text()
        
        # Ask user to confirm
        confirm = QMessageBox.question(
            self, 
            "Confirm Delete Record", 
            f"Are you sure you want to delete the record with {primary_key_column} = {primary_key_value}?\n\nThis action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirm == QMessageBox.Yes:
            self.delete_record(primary_key_column, primary_key_value)

    def delete_record(self, primary_key_column, primary_key_value):
        connection = self.create_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                # Prepare query
                query = f"DELETE FROM {self.current_table_name} WHERE {primary_key_column} = %s"
                cursor.execute(query, (primary_key_value,))
                connection.commit()
                
                # Check if any rows were affected
                if cursor.rowcount > 0:
                    QMessageBox.information(
                        self, 
                        "Record Deleted", 
                        f"Record with {primary_key_column} = {primary_key_value} has been successfully deleted."
                    )
                    self.show_table_contents(QListWidgetItem(self.current_table_name))
                else:
                    QMessageBox.warning(
                        self, 
                        "No Record Deleted", 
                        f"No record found with {primary_key_column} = {primary_key_value}."
                    )
            
            except mysql.connector.Error as err:
                QMessageBox.critical(
                    self, 
                    "Delete Error", 
                    f"Error deleting record:\n\n{err}"
                )
            finally:
                cursor.close()
                connection.close()
    
    def execute_custom_query(self):
        query = self.query_input.text().strip()
        if not query:
            QMessageBox.warning(self, "Empty Query", "Please enter a SQL query.")
            return
        
        # Check if it's a SELECT query
        if not query.lower().startswith("select"):
            confirm = QMessageBox.question(
                self,
                "Non-SELECT Query",
                "This appears to be a non-SELECT query. Continue?",
                QMessageBox.Yes | QMessageBox.No
            )
            if confirm == QMessageBox.No:
                return
        
        connection = self.create_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                cursor.execute(query)
                
                # For SELECT queries, fetch and display results
                if query.lower().startswith("select"):
                    rows = cursor.fetchall()
                    
                    if not rows:
                        QMessageBox.information(self, "Query Results", "Query returned no results.")
                        return
                    
                    # Get column names from the first row
                    columns = list(rows[0].keys())
                    
                    # Display the results
                    self.display_query_results(columns, rows)
                    QMessageBox.information(self, "Query Success", f"Query executed successfully. {len(rows)} rows returned.")
                else:
                    # For non-SELECT queries, just commit and show success message
                    connection.commit()
                    QMessageBox.information(self, "Query Success", f"Query executed successfully. {cursor.rowcount} rows affected.")
                    
                    self.list_tables()
            
            except mysql.connector.Error as err:
                QMessageBox.critical(self, "Query Error", str(err))
            finally:
                cursor.close()
                connection.close()

    def display_query_results(self, columns, rows):
        self.table_contents.clear()
        self.table_contents.setColumnCount(len(columns))
        
        header = self.table_contents.horizontalHeader()
        header.setDefaultSectionSize(150)
        header.setMinimumSectionSize(100)
        
        for col_idx, col_name in enumerate(columns):
            header_item = QTableWidgetItem(col_name)
            header_item.setTextAlignment(Qt.AlignCenter)
            self.table_contents.setHorizontalHeaderItem(col_idx, header_item)
        
        self.table_contents.setRowCount(len(rows))
        
        for row_idx, row_data in enumerate(rows):
            for col_idx, col_name in enumerate(columns):
                cell_data = row_data[col_name]
                item = QTableWidgetItem(str(cell_data) if cell_data is not None else '')
                item.setTextAlignment(Qt.AlignCenter)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.table_contents.setItem(row_idx, col_idx, item)

def main():
    # Create Application
    app = QApplication(sys.argv)
    # Show Main Window
    main_window = MySQLDatabaseApp()
    main_window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()