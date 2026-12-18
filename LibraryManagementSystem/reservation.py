
from datetime import date

class Reservation:

    def __init__(self, database):
        self.database = database

    def add_reservation(self, book_id, member_id):
        cursor = self.database.connection.cursor()

        cursor.execute(
            "SELECT book_id FROM books WHERE book_id=?",
            (book_id,)
        )

        if cursor.fetchone() is None:
            raise ValueError("Book not found")

        cursor.execute(
            "SELECT member_id FROM members WHERE member_id=?",
            (member_id,)
        )

        if cursor.fetchone() is None:
            raise ValueError("Member not found")

        cursor.execute("""
            INSERT INTO reservations
            (book_id, member_id, reservation_date, status)
            VALUES (?, ?, ?, ?)
        """, (book_id, member_id, date.today().isoformat(), "Pending"))

        self.database.connection.commit()

    def get_reservations(self):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            SELECT reservations.reservation_id,
                   books.title,
                   members.name,
                   reservations.reservation_date,
                   reservations.status
            FROM reservations
            JOIN books ON reservations.book_id = books.book_id
            JOIN members ON reservations.member_id = members.member_id
        """)

        return cursor.fetchall()

    def cancel_reservation(self, reservation_id):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            UPDATE reservations
            SET status = 'Cancelled'
            WHERE reservation_id=? AND status='Pending'
        """, (reservation_id,))

        if cursor.rowcount == 0:
            raise ValueError("Pending reservation not found")

        self.database.connection.commit()
