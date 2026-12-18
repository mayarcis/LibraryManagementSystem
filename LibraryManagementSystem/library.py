
from book import Book
from member import Member
from loan import Loan
from reservation import Reservation

class Library:

    def __init__(self, database):
        self.books = Book(database)
        self.members = Member(database)
        self.loans = Loan(database)
        self.reservations = Reservation(database)
