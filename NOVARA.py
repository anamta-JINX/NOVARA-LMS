import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import sys
from datetime import datetime

# ---------------------------- DATA FILE ---------------------------- #
DATA_FILE = os.path.join(os.path.expanduser('~'), 'library_data.txt')

# ---------------------------- DEFAULT DATA ---------------------------- #
DEFAULT_DATA = {
    'books': [
        {'title': '1984', 'author': 'George Orwell', 'book_id': '1', 'status': 'available'},
        {'title': 'To Kill a Mockingbird', 'author': 'Harper Lee', 'book_id': '2', 'status': 'available'},
        {'title': 'Pride and Prejudice', 'author': 'Jane Austen', 'book_id': '3', 'status': 'available'}
    ],
    'members': []
}

# ---------------------------- CLASSES ---------------------------- #
class Book:
    def __init__(self, title, author, book_id, status='available'):
        self.title = title
        self.author = author
        self.book_id = str(book_id)
        self.status = status
        self.borrowed_at = None

    def to_dict(self):
        return {'title': self.title, 'author': self.author, 'book_id': self.book_id,
                'status': self.status, 'borrowed_at': self.borrowed_at}

    @staticmethod
    def from_dict(d):
        b = Book(d['title'], d['author'], str(d['book_id']), d.get('status', 'available'))
        b.borrowed_at = d.get('borrowed_at', None)
        return b

class Member:
    def __init__(self, name, member_id):
        self.name = name
        self.member_id = str(member_id)
        self.borrowed_books = []

    def to_dict(self):
        return {'name': self.name, 'member_id': self.member_id, 'borrowed_books': self.borrowed_books}

    @staticmethod
    def from_dict(d):
        m = Member(d['name'], str(d['member_id']))
        m.borrowed_books = d.get('borrowed_books', [])
        return m

# ---------------------------- LIBRARY ---------------------------- #
class Library:
    def __init__(self):
        self.books = []
        self.members = []
        self.load_data()

    def add_book(self, book):
        if self.find_book(book.book_id):
            raise ValueError('Book ID already exists')
        self.books.append(book)
        self.save_data()

    def remove_book(self, book_id):
        book = self.find_book(str(book_id))
        if not book:
            raise ValueError('Book not found')
        if book.status == 'borrowed':
            raise ValueError('Cannot remove a borrowed book')
        self.books.remove(book)
        self.save_data()

    def borrow_book(self, book_id, member_id, member_name=None):
        book = self.find_book(str(book_id))
        if not book:
            raise ValueError('Book not found')
        if book.status == 'borrowed':
            raise ValueError('Book already borrowed')
        member = self.find_member(str(member_id))
        if not member:
            if not member_name:
                raise ValueError('Member name required for new member')
            member = Member(member_name, member_id)
            self.members.append(member)
        book.status = 'borrowed'
        book.borrowed_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        member.borrowed_books.append(book.book_id)
        self.save_data()

    def return_book(self, book_id, member_id):
        book = self.find_book(str(book_id))
        member = self.find_member(str(member_id))
        if not book or not member:
            raise ValueError('Book or member not found')
        if book.book_id not in member.borrowed_books:
            raise ValueError('This member did not borrow this book')
        book.status = 'available'
        book.borrowed_at = None
        member.borrowed_books.remove(book.book_id)
        self.save_data()

    def find_book(self, book_id):
        return next((b for b in self.books if b.book_id == str(book_id)), None)

    def find_member(self, member_id):
        return next((m for m in self.members if m.member_id == str(member_id)), None)

    def save_data(self):
        try:
            with open(DATA_FILE, 'w') as f:
                json.dump({'books': [b.to_dict() for b in self.books],
                           'members': [m.to_dict() for m in self.members]}, f, indent=2)
        except Exception as e:
            print(f"Error saving data: {e}")

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'w') as f:
                json.dump(DEFAULT_DATA, f, indent=2)
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                self.books = [Book.from_dict(b) for b in data.get('books', [])]
                self.members = [Member.from_dict(m) for m in data.get('members', [])]
        except Exception:
            self.books = [Book.from_dict(b) for b in DEFAULT_DATA['books']]
            self.members = []

# ---------------------------- GUI ---------------------------- #
class LibraryApp:
    def __init__(self, root):
        self.lib = Library()
        self.root = root
        self.root.title('Library Management System — Dark Mode')
        self.root.geometry('950x600')
        self.root.configure(bg='#0B1120')

        # Icon path for exe
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(__file__)
        icon_path = os.path.join(base_path, "favicon.ico")
        if os.path.exists(icon_path):
            self.root.iconbitmap(icon_path)

        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Treeview', background='#1E293B', fieldbackground='#1E293B',
                        foreground='#FAFAFA', rowheight=28, font=('Segoe UI', 10))
        style.configure('Treeview.Heading', background='#0B1120', foreground='#EADBC8',
                        font=('Segoe UI', 11, 'bold'))
        style.map('Treeview', background=[('selected', '#0D7DC4')], foreground=[('selected', '#FAFAFA')])

        # Header
        tk.Label(root, text='📚 NOVARA (LMS)', bg='#0B1120', fg='#EADBC8',
                 font=('Segoe UI', 22, 'bold'), pady=12).pack(fill='x')

        # Button Frame
        btn_frame = tk.Frame(root, bg='#0B1120')
        btn_frame.pack(pady=10)
        self.content_frame = tk.Frame(root, bg='#0B1120')
        self.content_frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Buttons
        def make_btn(text, cmd):
            btn = tk.Button(btn_frame, text=text, command=cmd, font=('Segoe UI', 10, 'bold'),
                            bg='#1E293B', fg='#EADBC8', relief='flat', width=20, height=1,
                            cursor='hand2', bd=0)
            btn.bind("<Enter>", lambda e: btn.config(bg='#0D7DC4', fg='#FAFAFA'))
            btn.bind("<Leave>", lambda e: btn.config(bg='#1E293B', fg='#EADBC8'))
            return btn

        make_btn('Home', self.show_books).grid(row=0, column=0, padx=10)
        make_btn('Add Book', self.show_add_book).grid(row=0, column=1, padx=10)
        make_btn('Remove Book', self.show_remove_book).grid(row=0, column=2, padx=10)
        make_btn('Books Status', self.show_books_status).grid(row=0, column=3, padx=10)

        tk.Label(root, text='© 2025 NOVARA (LMS) | Developed by Anamta | All Rights Reserved',
                 bg='#0B1120', fg='#CBD5E1', font=('Segoe UI', 9)).pack(side='bottom', pady=10)

        self.show_books()

    # -------------------- FRAME SWAPPING -------------------- #
    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    # -------------------- VIEW BOOKS -------------------- #
    def show_books(self):
        self.clear_content()
        tree = ttk.Treeview(self.content_frame, columns=('ID', 'Title', 'Author', 'Status'), show='headings')
        tree.pack(fill='both', expand=True)
        for col, width in zip(('ID', 'Title', 'Author', 'Status'), (100, 300, 200, 150)):
            tree.heading(col, text=col)
            tree.column(col, width=width, anchor='center')

        for b in self.lib.books:
            status_display = '✅ Available' if b.status == 'available' else '❌ Borrowed'
            tree.insert('', 'end', values=(b.book_id, b.title, b.author, status_display))

    # -------------------- ADD BOOK -------------------- #
    def show_add_book(self):
        self.clear_content()
        tk.Label(self.content_frame, text="Add Book", bg='#0B1120', fg='#EADBC8', font=('Segoe UI', 16, 'bold')).pack(pady=10)
        form = tk.Frame(self.content_frame, bg='#0B1120')
        form.pack(pady=5)

        tk.Label(form, text="Book Title:", bg='#0B1120', fg='#EADBC8').grid(row=0, column=0, padx=5, pady=5)
        title_entry = tk.Entry(form)
        title_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text="Author:", bg='#0B1120', fg='#EADBC8').grid(row=1, column=0, padx=5, pady=5)
        author_entry = tk.Entry(form)
        author_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form, text="Book ID:", bg='#0B1120', fg='#EADBC8').grid(row=2, column=0, padx=5, pady=5)
        id_entry = tk.Entry(form)
        id_entry.grid(row=2, column=1, padx=5, pady=5)

        def add_action():
            title = title_entry.get().strip()
            author = author_entry.get().strip()
            book_id = id_entry.get().strip()
            if not (title and author and book_id):
                messagebox.showerror("Error", "All fields required")
                return
            try:
                self.lib.add_book(Book(title, author, book_id))
                messagebox.showinfo("Success", "Book added")
                self.show_books()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(self.content_frame, text="Add Book", command=add_action, bg='#1E293B', fg='#EADBC8', width=15).pack(pady=10)

    # -------------------- REMOVE BOOK -------------------- #
    def show_remove_book(self):
        self.clear_content()
        tk.Label(self.content_frame, text="Remove Book", bg='#0B1120', fg='#EADBC8', font=('Segoe UI', 16, 'bold')).pack(pady=10)
        tk.Label(self.content_frame, text="Book ID:", bg='#0B1120', fg='#EADBC8').pack()
        id_entry = tk.Entry(self.content_frame)
        id_entry.pack(pady=5)

        def remove_action():
            book_id = id_entry.get().strip()
            if not book_id:
                return
            try:
                self.lib.remove_book(book_id)
                messagebox.showinfo("Success", "Book removed")
                self.show_books()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(self.content_frame, text="Remove Book", command=remove_action, bg='#1E293B', fg='#EADBC8', width=15).pack(pady=10)

    # -------------------- BOOKS STATUS -------------------- #
    def show_books_status(self):
        self.clear_content()
        tk.Label(self.content_frame, text="Books Borrow Report", bg='#0B1120', fg='#EADBC8', font=('Segoe UI', 16, 'bold')).pack(pady=10)

        # Borrow button
        tk.Button(self.content_frame, text="Borrow Book", command=self.show_borrow_book, bg='#1E293B', fg='#EADBC8', width=20).pack(pady=5)

        # Borrow report table
        tree_frame = tk.Frame(self.content_frame, bg='#0B1120')
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        columns = ('Book ID', 'Title', 'Member Name', 'Member ID', 'Borrowed At')
        self.borrow_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        for col in columns:
            self.borrow_tree.heading(col, text=col)
            self.borrow_tree.column(col, anchor='center', width=150)
        self.borrow_tree.pack(fill='both', expand=True)

        # Return selected book button
        tk.Button(self.content_frame, text="Return Selected Book", command=self.return_selected_book,
                  bg='#1E293B', fg='#EADBC8', width=25).pack(pady=10)

        self.update_borrow_report()

    def update_borrow_report(self):
        for row in self.borrow_tree.get_children():
            self.borrow_tree.delete(row)
        for member in self.lib.members:
            for book_id in member.borrowed_books:
                book = self.lib.find_book(book_id)
                borrowed_at = getattr(book, 'borrowed_at', 'N/A')
                self.borrow_tree.insert('', 'end', values=(book.book_id, book.title, member.name, member.member_id, borrowed_at))
        if not self.borrow_tree.get_children():
            self.borrow_tree.insert('', 'end', values=("—", "No books borrowed", "—", "—", "—"))

    # -------------------- BORROW BOOK FRAME -------------------- #
    def show_borrow_book(self):
        self.clear_content()
        tk.Label(self.content_frame, text="📚 Borrow Book", bg='#0B1120', fg='#EADBC8', font=('Segoe UI', 16, 'bold')).pack(pady=10)

        form_frame = tk.Frame(self.content_frame, bg='#0B1120')
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Book ID:", bg='#0B1120', fg='#EADBC8', font=('Segoe UI', 12)).grid(row=0, column=0, padx=10, pady=5)
        book_id_entry = tk.Entry(form_frame, font=('Segoe UI', 12))
        book_id_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form_frame, text="Member ID:", bg='#0B1120', fg='#EADBC8', font=('Segoe UI', 12)).grid(row=1, column=0, padx=10, pady=5)
        member_id_entry = tk.Entry(form_frame, font=('Segoe UI', 12))
        member_id_entry.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(form_frame, text="Member Name (if new):", bg='#0B1120', fg='#EADBC8', font=('Segoe UI', 12)).grid(row=2, column=0, padx=10, pady=5)
        member_name_entry = tk.Entry(form_frame, font=('Segoe UI', 12))
        member_name_entry.grid(row=2, column=1, padx=10, pady=5)

        def borrow_action():
            book_id = book_id_entry.get().strip()
            member_id = member_id_entry.get().strip()
            member_name = member_name_entry.get().strip() or None
            if not book_id or not member_id:
                messagebox.showerror("Error", "Book ID and Member ID required")
                return
            try:
                self.lib.borrow_book(book_id, member_id, member_name)
                messagebox.showinfo("Success", "Book borrowed successfully")
                self.show_books_status()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(form_frame, text="Borrow Book", command=borrow_action, bg='#1E293B', fg='#EADBC8', width=20).grid(row=3, column=0, columnspan=2, pady=10)

    # -------------------- RETURN SELECTED BOOK -------------------- #
    def return_selected_book(self):
        selected = self.borrow_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a book to return")
            return
        item = self.borrow_tree.item(selected[0])
        book_id, _, _, member_id, _ = item['values']
        try:
            self.lib.return_book(book_id, member_id)
            messagebox.showinfo("Success", "Book returned")
            self.show_books_status()
        except Exception as e:
            messagebox.showerror("Error", str(e))

# ---------------------------- RUN ---------------------------- #
if __name__ == '__main__':
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()
