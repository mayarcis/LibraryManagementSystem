
class Member:

    def __init__(self, database):
        self.database = database

    def add_member(self, name, phone, email):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            INSERT INTO members (name, phone, email)
            VALUES (?, ?, ?)
        """, (name, phone, email))

        self.database.connection.commit()

    def update_member(self, member_id, name, phone, email):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            UPDATE members
            SET name=?, phone=?, email=?
            WHERE member_id=?
        """, (name, phone, email, member_id))

        self.database.connection.commit()

    def delete_member(self, member_id):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            DELETE FROM members WHERE member_id=?
        """, (member_id,))

        self.database.connection.commit()

    def get_members(self):
        cursor = self.database.connection.cursor()

        cursor.execute("SELECT * FROM members")

        return cursor.fetchall()

    def search_members(self, keyword):
        cursor = self.database.connection.cursor()

        cursor.execute("""
            SELECT * FROM members
            WHERE name LIKE ? OR phone LIKE ? OR email LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))

        return cursor.fetchall()
