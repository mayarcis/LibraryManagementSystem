
class Book:

    def __init__(self, database):
        self.database = database

    def add_book(self, title, author, category, year, quantity):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            INSERT INTO books (title, author, category, year, quantity)
            VALUES (?, ?, ?, ?, ?)
        """, (title, author, category, year, quantity))

        self.database.connection.commit()

    def update_book(self, book_id, title, author, category, year, quantity):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            UPDATE books
            SET title=?, author=?, category=?, year=?, quantity=?
            WHERE book_id=?
        """, (title, author, category, year, quantity, book_id))

        self.database.connection.commit()

    def delete_book(self, book_id):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            DELETE FROM books WHERE book_id=?
        """, (book_id,))

        self.database.connection.commit()

    def get_books(self):
        cursor = self.database.connection.cursor()

        cursor.execute("SELECT * FROM books")

        return cursor.fetchall()

    def search_books(self, keyword):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            SELECT * FROM books
            WHERE title LIKE ? OR author LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%"))

        return cursor.fetchall()
