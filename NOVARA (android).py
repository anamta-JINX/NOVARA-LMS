# novara_kivy.py
import os
import json
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.core.window import Window

# ---------------------------- DATA FILE ---------------------------- #
DATA_FILE = 'library_data.txt'
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w') as f:
        json.dump({'books': [], 'members': []}, f)

# ---------------------------- CLASSES ---------------------------- #
class Book:
    def __init__(self, title, author, book_id, status='available'):
        self.title = title
        self.author = author
        self.book_id = str(book_id)
        self.status = status

    def to_dict(self):
        return {'title': self.title, 'author': self.author, 'book_id': self.book_id, 'status': self.status}

    @staticmethod
    def from_dict(d):
        return Book(d['title'], d['author'], str(d['book_id']), d.get('status', 'available'))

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

    def save_data(self):
        with open(DATA_FILE, 'w') as f:
            json.dump({
                'books': [b.to_dict() for b in self.books],
                'members': [m.to_dict() for m in self.members]
            }, f, indent=2)

    def load_data(self):
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                self.books = [Book.from_dict(b) for b in data.get('books', [])]
                self.members = [Member.from_dict(m) for m in data.get('members', [])]
        except Exception:
            self.books = []
            self.members = []

    def add_book(self, book):
        if any(b.book_id == book.book_id for b in self.books):
            raise ValueError("Book ID already exists")
        self.books.append(book)
        self.save_data()

    def remove_book(self, book_id):
        book = next((b for b in self.books if b.book_id == book_id), None)
        if not book:
            raise ValueError("Book not found")
        if book.status == 'borrowed':
            raise ValueError("Cannot remove a borrowed book")
        self.books.remove(book)
        self.save_data()

    def borrow_book(self, book_id, member_id, member_name=None):
        book = next((b for b in self.books if b.book_id == book_id), None)
        if not book:
            raise ValueError("Book not found")
        if book.status == 'borrowed':
            raise ValueError("Book already borrowed")
        member = next((m for m in self.members if m.member_id == member_id), None)
        if not member:
            if not member_name:
                raise ValueError("Member name required for new member")
            member = Member(member_name, member_id)
            self.members.append(member)
        book.status = 'borrowed'
        member.borrowed_books.append(book.book_id)
        self.save_data()

    def return_book(self, book_id, member_id):
        book = next((b for b in self.books if b.book_id == book_id), None)
        member = next((m for m in self.members if m.member_id == member_id), None)
        if not book or not member:
            raise ValueError("Book or member not found")
        if book_id not in member.borrowed_books:
            raise ValueError("This member did not borrow this book")
        book.status = 'available'
        member.borrowed_books.remove(book_id)
        self.save_data()

# ---------------------------- GUI ---------------------------- #
class LibraryUI(BoxLayout):
    def __init__(self, lib, **kwargs):
        super().__init__(orientation='vertical', spacing=10, padding=10, **kwargs)
        self.lib = lib

        self.title_label = Label(text="📚 NOVARA Library", font_size=24, size_hint_y=None, height=40)
        self.add_widget(self.title_label)

        # Scrollable book list
        self.scroll = ScrollView(size_hint=(1, 0.7))
        self.book_list = BoxLayout(orientation='vertical', size_hint_y=None)
        self.book_list.bind(minimum_height=self.book_list.setter('height'))
        self.scroll.add_widget(self.book_list)
        self.add_widget(self.scroll)

        # Buttons
        btn_layout = BoxLayout(size_hint=(1, 0.15), spacing=5)
        btn_layout.add_widget(Button(text="Add Book", on_release=self.add_book))
        btn_layout.add_widget(Button(text="Remove Book", on_release=self.remove_book))
        btn_layout.add_widget(Button(text="Borrow Book", on_release=self.borrow_book))
        btn_layout.add_widget(Button(text="Return Book", on_release=self.return_book))
        self.add_widget(btn_layout)

        self.refresh()

    def refresh(self):
        self.book_list.clear_widgets()
        for b in self.lib.books:
            status = "✅ Available" if b.status == "available" else "❌ Borrowed"
            self.book_list.add_widget(Label(text=f"{b.book_id} | {b.title} by {b.author} - {status}",
                                            size_hint_y=None, height=30))

    # ---------------- BUTTON FUNCTIONS ---------------- #
    def add_book(self, instance):
        self.popup_form("Add Book", ["Book ID", "Title", "Author"], self._add_book)

    def _add_book(self, values):
        try:
            self.lib.add_book(Book(values[1], values[2], values[0]))
            self.refresh()
        except Exception as e:
            self.show_error(str(e))

    def remove_book(self, instance):
        self.popup_form("Remove Book", ["Book ID"], self._remove_book)

    def _remove_book(self, values):
        try:
            self.lib.remove_book(values[0])
            self.refresh()
        except Exception as e:
            self.show_error(str(e))

    def borrow_book(self, instance):
        self.popup_form("Borrow Book", ["Book ID", "Member ID", "Member Name (if new)"], self._borrow_book)

    def _borrow_book(self, values):
        try:
            self.lib.borrow_book(values[0], values[1], values[2])
            self.refresh()
        except Exception as e:
            self.show_error(str(e))

    def return_book(self, instance):
        self.popup_form("Return Book", ["Book ID", "Member ID"], self._return_book)

    def _return_book(self, values):
        try:
            self.lib.return_book(values[0], values[1])
            self.refresh()
        except Exception as e:
            self.show_error(str(e))

    # ---------------- POPUP FORM ---------------- #
    def popup_form(self, title, fields, callback):
        layout = BoxLayout(orientation='vertical', spacing=5, padding=10)
        inputs = []
        for field in fields:
            ti = TextInput(hint_text=field, multiline=False)
            layout.add_widget(ti)
            inputs.append(ti)

        btn = Button(text="Submit", size_hint_y=None, height=40)
        layout.add_widget(btn)
        popup = Popup(title=title, content=layout, size_hint=(0.8, 0.5))
        btn.bind(on_release=lambda x: [callback([i.text for i in inputs]), popup.dismiss()])
        popup.open()

    def show_error(self, msg):
        popup = Popup(title="Error", content=Label(text=msg), size_hint=(0.7, 0.3))
        popup.open()

# ---------------------------- APP ---------------------------- #
class LibraryApp(App):
    def build(self):
        lib = Library()
        return LibraryUI(lib)
    
class LibraryApp(App):
    def build(self):
        # Set window icon for desktop
        if os.path.exists("favicon.ico"):
            Window.set_icon("favicon.ico")
        lib = Library()
        return LibraryUI(lib)

if __name__ == "__main__":
    LibraryApp().run()
