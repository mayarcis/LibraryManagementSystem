
import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from library import Library

db = Database()
library = Library(db)

window = tk.Tk()
window.title("Library Management System")
window.geometry("1100x700")
window.configure(bg="#f2f4f7")

sidebar = tk.Frame(window, bg="#172b4d", width=220)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

content = tk.Frame(window, bg="#f2f4f7")
content.pack(side="right", fill="both", expand=True)


def clear_content():
    for widget in content.winfo_children():
        widget.destroy()


def show_dashboard():
    clear_content()

    tk.Label(
        content,
        text="Dashboard",
        font=("Arial", 24, "bold"),
        bg="#f2f4f7",
        fg="#172b4d"
    ).pack(anchor="w", padx=30, pady=30)

    books_count = len(library.books.get_books())
    members_count = len(library.members.get_members())
    loans_count = len([
        loan for loan in library.loans.get_loans()
        if not loan[5]
    ])
    overdue_count = len(library.loans.get_overdue_loans())

    cards = [
        ("Total Books", books_count),
        ("Total Members", members_count),
        ("Active Loans", loans_count),
        ("Overdue Books", overdue_count)
    ]

    for title, count in cards:
        tk.Label(
            content,
            text=f"{title}: {count}",
            font=("Arial", 18),
            bg="white",
            width=25,
            pady=20
        ).pack(padx=30, pady=10, anchor="w")


def show_books():
    selected_book_id = None
    clear_content()

    tk.Label(
        content,
        text="Book Management",
        font=("Arial", 24, "bold"),
        bg="#f2f4f7",
        fg="#172b4d"
    ).pack(anchor="w", padx=25, pady=20)

    form = tk.Frame(content, bg="white", padx=15, pady=15)
    form.pack(fill="x", padx=25)

    labels = ["Title", "Author", "Category", "Year", "Quantity"]
    entries = []

    for i, label in enumerate(labels):
        tk.Label(
            form,
            text=label,
            bg="white",
            font=("Arial", 10, "bold")
        ).grid(row=0, column=i, padx=5, pady=5)

        entry = tk.Entry(form, width=17)
        entry.grid(row=1, column=i, padx=5, pady=5)
        entries.append(entry)

    search_frame = tk.Frame(content, bg="#f2f4f7")
    search_frame.pack(fill="x", padx=25, pady=15)

    search_entry = tk.Entry(search_frame, width=35)
    search_entry.pack(side="left", padx=5)

    columns = ("ID", "Title", "Author", "Category", "Year", "Quantity")

    table = ttk.Treeview(
        content,
        columns=columns,
        show="headings",
        height=12
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=110, anchor="center")

    table.pack(fill="both", expand=True, padx=25, pady=10)

    def refresh_books(keyword=""):
        for item in table.get_children():
            table.delete(item)

        books = library.books.search_books(keyword) if keyword else library.books.get_books()

        for book in books:
            table.insert("", "end", values=book)

    def clear_fields():
        nonlocal selected_book_id
        selected_book_id = None

        for entry in entries:
            entry.delete(0, tk.END)

        table.selection_remove(table.selection())

    def add_book():
        values = [entry.get().strip() for entry in entries]

        if not values[0] or not values[1] or not values[3] or not values[4]:
            messagebox.showerror("Error", "Please fill in the required fields")
            return

        try:
            year = int(values[3])
            quantity = int(values[4])

            if year < 0 or quantity < 0:
                raise ValueError

        except ValueError:
            messagebox.showerror("Error", "Year and Quantity must be positive numbers")
            return

        library.books.add_book(
            values[0], values[1], values[2], year, quantity
        )

        messagebox.showinfo("Success", "Book added successfully")
        clear_fields()
        refresh_books()

    def update_book():
        nonlocal selected_book_id

        if selected_book_id is None:
            messagebox.showwarning("Warning", "Please select a book first")
            return

        values = [entry.get().strip() for entry in entries]

        if not values[0] or not values[1] or not values[3] or not values[4]:
            messagebox.showerror("Error", "Please fill in the required fields")
            return

        try:
            year = int(values[3])
            quantity = int(values[4])

            if year < 0 or quantity < 0:
                raise ValueError

        except ValueError:
            messagebox.showerror("Error", "Year and Quantity must be positive numbers")
            return

        library.books.update_book(
            selected_book_id,
            values[0], values[1], values[2], year, quantity
        )

        messagebox.showinfo("Success", "Book updated successfully")
        clear_fields()
        refresh_books()

    def delete_book():
        nonlocal selected_book_id

        if selected_book_id is None:
            messagebox.showwarning("Warning", "Please select a book first")
            return

        confirm = messagebox.askyesno(
            "Confirm",
            "Are you sure you want to delete this book?"
        )

        if confirm:
            try:
                library.books.delete_book(selected_book_id)
                messagebox.showinfo("Success", "Book deleted successfully")
                clear_fields()
                refresh_books()

            except Exception:
                messagebox.showerror(
                    "Error",
                    "This book is connected to loan or reservation records"
                )

    def select_book(event):
        nonlocal selected_book_id

        selected = table.selection()

        if not selected:
            return

        book = table.item(selected[0], "values")
        selected_book_id = int(book[0])

        for i in range(5):
            entries[i].delete(0, tk.END)
            entries[i].insert(0, book[i + 1])

    table.bind("<<TreeviewSelect>>", select_book)

    tk.Button(
        form, text="Add Book", bg="#2878c7", fg="white",
        width=13, command=add_book
    ).grid(row=2, column=0, padx=5, pady=15)

    tk.Button(
        form, text="Update Book", bg="#e6a23c", fg="white",
        width=13, command=update_book
    ).grid(row=2, column=1, padx=5, pady=15)

    tk.Button(
        form, text="Delete Book", bg="#d9534f", fg="white",
        width=13, command=delete_book
    ).grid(row=2, column=2, padx=5, pady=15)

    tk.Button(
        form, text="Clear", bg="#777777", fg="white",
        width=13, command=clear_fields
    ).grid(row=2, column=3, padx=5, pady=15)

    tk.Button(
        search_frame,
        text="Search",
        bg="#2878c7",
        fg="white",
        command=lambda: refresh_books(search_entry.get().strip())
    ).pack(side="left", padx=5)

    tk.Button(
        search_frame,
        text="Show All",
        command=lambda: [
            search_entry.delete(0, tk.END),
            refresh_books()
        ]
    ).pack(side="left", padx=5)

    refresh_books()


def show_members():
    selected_member_id = None
    clear_content()

    tk.Label(
        content,
        text="Member Management",
        font=("Arial", 24, "bold"),
        bg="#f2f4f7",
        fg="#172b4d"
    ).pack(anchor="w", padx=25, pady=20)

    form = tk.Frame(content, bg="white", padx=15, pady=15)
    form.pack(fill="x", padx=25)

    labels = ["Name", "Phone", "Email"]
    entries = []

    for i, label in enumerate(labels):
        tk.Label(
            form,
            text=label,
            bg="white",
            font=("Arial", 10, "bold")
        ).grid(row=0, column=i, padx=10, pady=5)

        entry = tk.Entry(form, width=25)
        entry.grid(row=1, column=i, padx=10, pady=5)
        entries.append(entry)

    search_frame = tk.Frame(content, bg="#f2f4f7")
    search_frame.pack(fill="x", padx=25, pady=15)

    search_entry = tk.Entry(search_frame, width=35)
    search_entry.pack(side="left", padx=5)

    columns = ("ID", "Name", "Phone", "Email")

    table = ttk.Treeview(
        content,
        columns=columns,
        show="headings",
        height=13
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=150, anchor="center")

    table.pack(fill="both", expand=True, padx=25, pady=10)

    def refresh_members(keyword=""):
        for item in table.get_children():
            table.delete(item)

        members = library.members.search_members(keyword) if keyword else library.members.get_members()

        for member in members:
            table.insert("", "end", values=member)

    def clear_fields():
        nonlocal selected_member_id
        selected_member_id = None

        for entry in entries:
            entry.delete(0, tk.END)

        table.selection_remove(table.selection())

    def add_member():
        values = [entry.get().strip() for entry in entries]

        if not values[0]:
            messagebox.showerror("Error", "Name is required")
            return

        library.members.add_member(
            values[0], values[1], values[2]
        )

        messagebox.showinfo("Success", "Member added successfully")
        clear_fields()
        refresh_members()

    def update_member():
        nonlocal selected_member_id

        if selected_member_id is None:
            messagebox.showwarning("Warning", "Please select a member first")
            return

        values = [entry.get().strip() for entry in entries]

        if not values[0]:
            messagebox.showerror("Error", "Name is required")
            return

        library.members.update_member(
            selected_member_id,
            values[0], values[1], values[2]
        )

        messagebox.showinfo("Success", "Member updated successfully")
        clear_fields()
        refresh_members()

    def delete_member():
        nonlocal selected_member_id

        if selected_member_id is None:
            messagebox.showwarning("Warning", "Please select a member first")
            return

        confirm = messagebox.askyesno(
            "Confirm",
            "Are you sure you want to delete this member?"
        )

        if confirm:
            try:
                library.members.delete_member(selected_member_id)
                messagebox.showinfo("Success", "Member deleted successfully")
                clear_fields()
                refresh_members()

            except Exception:
                messagebox.showerror(
                    "Error",
                    "This member is connected to loan or reservation records"
                )

    def select_member(event):
        nonlocal selected_member_id

        selected = table.selection()

        if not selected:
            return

        member = table.item(selected[0], "values")
        selected_member_id = int(member[0])

        for i in range(3):
            entries[i].delete(0, tk.END)
            entries[i].insert(0, member[i + 1])

    table.bind("<<TreeviewSelect>>", select_member)

    tk.Button(
        form, text="Add Member", bg="#2878c7", fg="white",
        width=15, command=add_member
    ).grid(row=2, column=0, padx=5, pady=15)

    tk.Button(
        form, text="Update Member", bg="#e6a23c", fg="white",
        width=15, command=update_member
    ).grid(row=2, column=1, padx=5, pady=15)

    tk.Button(
        form, text="Delete Member", bg="#d9534f", fg="white",
        width=15, command=delete_member
    ).grid(row=2, column=2, padx=5, pady=15)

    tk.Button(
        form, text="Clear", bg="#777777", fg="white",
        width=15, command=clear_fields
    ).grid(row=2, column=3, padx=5, pady=15)

    tk.Button(
        search_frame,
        text="Search",
        bg="#2878c7",
        fg="white",
        command=lambda: refresh_members(search_entry.get().strip())
    ).pack(side="left", padx=5)

    tk.Button(
        search_frame,
        text="Show All",
        command=lambda: [
            search_entry.delete(0, tk.END),
            refresh_members()
        ]
    ).pack(side="left", padx=5)

    refresh_members()


def show_loans():
    clear_content()

    tk.Label(
        content,
        text="Loan Management",
        font=("Arial", 24, "bold"),
        bg="#f2f4f7",
        fg="#172b4d"
    ).pack(anchor="w", padx=25, pady=20)

    form = tk.Frame(content, bg="white", padx=15, pady=15)
    form.pack(fill="x", padx=25)

    books = library.books.get_books()
    members = library.members.get_members()

    book_options = [
        f"{book[0]} - {book[1]}" for book in books
    ]

    member_options = [
        f"{member[0]} - {member[1]}" for member in members
    ]

    tk.Label(
        form, text="Select Book", bg="white"
    ).grid(row=0, column=0, padx=10, pady=5)

    book_combo = ttk.Combobox(
        form,
        values=book_options,
        state="readonly",
        width=25
    )
    book_combo.grid(row=1, column=0, padx=10, pady=5)

    tk.Label(
        form, text="Select Member", bg="white"
    ).grid(row=0, column=1, padx=10, pady=5)

    member_combo = ttk.Combobox(
        form,
        values=member_options,
        state="readonly",
        width=25
    )
    member_combo.grid(row=1, column=1, padx=10, pady=5)

    tk.Label(
        form, text="Loan Period (Days)", bg="white"
    ).grid(row=0, column=2, padx=10, pady=5)

    days_entry = tk.Entry(form, width=15)
    days_entry.insert(0, "14")
    days_entry.grid(row=1, column=2, padx=10, pady=5)

    columns = (
        "Loan ID", "Book", "Member",
        "Borrow Date", "Due Date", "Return Date"
    )

    table = ttk.Treeview(
        content,
        columns=columns,
        show="headings",
        height=12
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=125, anchor="center")

    table.pack(fill="both", expand=True, padx=25, pady=15)

    def refresh_loans():
        for item in table.get_children():
            table.delete(item)

        for loan in library.loans.get_loans():
            table.insert("", "end", values=loan)

    def borrow():
        if not book_combo.get() or not member_combo.get():
            messagebox.showerror(
                "Error", "Please select a book and a member"
            )
            return

        try:
            book_id = int(book_combo.get().split(" - ")[0])
            member_id = int(member_combo.get().split(" - ")[0])
            days = int(days_entry.get())

            if days <= 0:
                raise ValueError("Loan period must be greater than zero")

            library.loans.borrow_book(book_id, member_id, days)

            messagebox.showinfo(
                "Success", "Book borrowed successfully"
            )

            show_loans()

        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def return_book():
        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Warning", "Please select a loan first"
            )
            return

        loan = table.item(selected[0], "values")

        if loan[5]:
            messagebox.showwarning(
                "Warning", "This book has already been returned"
            )
            return

        try:
            library.loans.return_book(int(loan[0]))

            messagebox.showinfo(
                "Success", "Book returned successfully"
            )

            refresh_loans()

        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def show_overdue():
        overdue = library.loans.get_overdue_loans()

        if not overdue:
            messagebox.showinfo(
                "Overdue Books", "There are no overdue books"
            )
            return

        result = "Overdue Books:\n\n"

        for loan in overdue:
            result += (
                f"Loan ID: {loan[0]}\n"
                f"Book: {loan[1]}\n"
                f"Member: {loan[2]}\n"
                f"Due Date: {loan[3]}\n\n"
            )

        messagebox.showinfo("Overdue Books", result)

    tk.Button(
        form,
        text="Borrow Book",
        bg="#2878c7",
        fg="white",
        width=15,
        command=borrow
    ).grid(row=2, column=0, pady=15)

    tk.Button(
        form,
        text="Return Book",
        bg="#e6a23c",
        fg="white",
        width=15,
        command=return_book
    ).grid(row=2, column=1, pady=15)

    tk.Button(
        form,
        text="Overdue Books",
        bg="#d9534f",
        fg="white",
        width=15,
        command=show_overdue
    ).grid(row=2, column=2, pady=15)

    refresh_loans()



def show_reservations():
    clear_content()

    tk.Label(
        content,
        text="Reservation Management",
        font=("Arial", 24, "bold"),
        bg="#f2f4f7",
        fg="#172b4d"
    ).pack(anchor="w", padx=25, pady=20)

    form = tk.Frame(content, bg="white", padx=15, pady=15)
    form.pack(fill="x", padx=25)

    books = library.books.get_books()
    members = library.members.get_members()

    book_options = [f"{book[0]} - {book[1]}" for book in books]
    member_options = [f"{member[0]} - {member[1]}" for member in members]

    tk.Label(form, text="Select Book", bg="white").grid(
        row=0, column=0, padx=10
    )
    book_combo = ttk.Combobox(
        form, values=book_options, state="readonly", width=25
    )
    book_combo.grid(row=1, column=0, padx=10, pady=10)

    tk.Label(form, text="Select Member", bg="white").grid(
        row=0, column=1, padx=10
    )
    member_combo = ttk.Combobox(
        form, values=member_options, state="readonly", width=25
    )
    member_combo.grid(row=1, column=1, padx=10, pady=10)

    columns = ("ID", "Book", "Member", "Date", "Status")

    table = ttk.Treeview(
        content,
        columns=columns,
        show="headings",
        height=13
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=140, anchor="center")

    table.pack(fill="both", expand=True, padx=25, pady=15)

    def refresh_reservations():
        for item in table.get_children():
            table.delete(item)

        reservations = library.reservations.get_reservations()

        for reservation in reservations:
            table.insert("", "end", values=reservation)

    def add_reservation():
        if not book_combo.get() or not member_combo.get():
            messagebox.showerror(
                "Error", "Please select a book and a member"
            )
            return

        try:
            book_id = int(book_combo.get().split(" - ")[0])
            member_id = int(member_combo.get().split(" - ")[0])

            library.reservations.add_reservation(book_id, member_id)

            messagebox.showinfo(
                "Success", "Reservation added successfully"
            )
            refresh_reservations()

        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def cancel_reservation():
        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Warning", "Please select a reservation"
            )
            return

        reservation = table.item(selected[0], "values")

        try:
            library.reservations.cancel_reservation(int(reservation[0]))

            messagebox.showinfo(
                "Success", "Reservation cancelled successfully"
            )
            refresh_reservations()

        except ValueError as error:
            messagebox.showerror("Error", str(error))

    tk.Button(
        form,
        text="Add Reservation",
        bg="#2878c7",
        fg="white",
        width=18,
        command=add_reservation
    ).grid(row=2, column=0, pady=10)

    tk.Button(
        form,
        text="Cancel Reservation",
        bg="#d9534f",
        fg="white",
        width=18,
        command=cancel_reservation
    ).grid(row=2, column=1, pady=10)

    refresh_reservations()


tk.Label(
    sidebar,
    text="Library System",
    font=("Arial", 18, "bold"),
    bg="#172b4d",
    fg="white"
).pack(pady=30)

buttons = [
    ("Dashboard", show_dashboard),
    ("Books", show_books),
    ("Members", show_members),
    ("Loans", show_loans),
    ("Reservations", show_reservations)
]

for name, function in buttons:
    tk.Button(
        sidebar,
        text=name,
        font=("Arial", 12),
        bg="#172b4d",
        fg="white",
        activebackground="#29466d",
        activeforeground="white",
        relief="flat",
        command=function
    ).pack(fill="x", padx=15, pady=7, ipady=10)


show_dashboard()

window.mainloop()

db.close()
