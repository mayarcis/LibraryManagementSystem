
from datetime import date, timedelta

class Loan:

    def __init__(self, database):
        self.database = database

    def borrow_book(self, book_id, member_id, days=14):
        cursor = self.database.connection.cursor()

        cursor.execute(
            "SELECT quantity FROM books WHERE book_id=?",
            (book_id,)
        )
        book = cursor.fetchone()

        if book is None:
            raise ValueError("Book not found")

        if book[0] <= 0:
            raise ValueError("Book is not available")

        cursor.execute(
            "SELECT member_id FROM members WHERE member_id=?",
            (member_id,)
        )
        member = cursor.fetchone()

        if member is None:
            raise ValueError("Member not found")

        borrow_date = date.today()
        due_date = borrow_date + timedelta(days=days)

        cursor.execute("""
            INSERT INTO loans
            (book_id, member_id, borrow_date, due_date)
            VALUES (?, ?, ?, ?)
        """, (book_id, member_id, borrow_date.isoformat(),
              due_date.isoformat()))

        cursor.execute("""
            UPDATE books
            SET quantity = quantity - 1
            WHERE book_id = ?
        """, (book_id,))

        self.database.connection.commit()

    def return_book(self, loan_id):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            SELECT book_id FROM loans
            WHERE loan_id=? AND return_date IS NULL
        """, (loan_id,))

        loan = cursor.fetchone()

        if loan is None:
            raise ValueError("Active loan not found")

        book_id = loan[0]
        return_date = date.today().isoformat()

        cursor.execute("""
            UPDATE loans
            SET return_date=?
            WHERE loan_id=?
        """, (return_date, loan_id))

        cursor.execute("""
            UPDATE books
            SET quantity = quantity + 1
            WHERE book_id=?
        """, (book_id,))

        self.database.connection.commit()

    def get_loans(self):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            SELECT loans.loan_id, books.title, members.name,
                   loans.borrow_date, loans.due_date,
                   loans.return_date
            FROM loans
            JOIN books ON loans.book_id = books.book_id
            JOIN members ON loans.member_id = members.member_id
        """)

        return cursor.fetchall()

    def get_overdue_loans(self):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            SELECT loans.loan_id, books.title, members.name,
                   loans.due_date
            FROM loans
            JOIN books ON loans.book_id = books.book_id
            JOIN members ON loans.member_id = members.member_id
            WHERE loans.return_date IS NULL
            AND loans.due_date < ?
        """, (date.today().isoformat(),))

        return cursor.fetchall()
