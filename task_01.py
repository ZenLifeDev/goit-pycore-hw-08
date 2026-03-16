import pickle
from collections import UserDict
from datetime import datetime, timedelta, date
from typing import Callable


class Field:
    """Базовий клас для полів запису контакту."""

    def __init__(self, value):
        self.value = value

    def __str__(self) -> str:
        return str(self.value)


class Name(Field):
    """Поле імені контакту."""
    pass


class Phone(Field):
    """Поле номера телефону. Валідує рівно 10 цифр."""

    def __init__(self, value: str):
        # Перевірити що номер складається рівно з 10 цифр
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone number must be 10 digits.")
        super().__init__(value)


class Birthday(Field):
    """Поле дати народження у форматі ДД.ММ.РРРР."""

    def __init__(self, value: str):
        # Спробувати розібрати рядок у дату
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


class Record:
    """Запис контакту: ім'я, список телефонів та дата народження."""

    def __init__(self, name: str):
        # Зберегти ім'я як об'єкт Name
        self.name = Name(name)
        # Ініціалізувати порожній список телефонів
        self.phones = []
        # День народження спочатку відсутній
        self.birthday = None

    def add_phone(self, phone: str) -> None:
        """
        Додати номер телефону до запису.

        Args:
            phone (str): Номер телефону (10 цифр).
        """
        self.phones.append(Phone(phone))

    def remove_phone(self, phone: str) -> None:
        """
        Видалити номер телефону з запису.

        Args:
            phone (str): Номер телефону для видалення.
        """
        # Знайти і видалити телефон зі списку
        self.phones = [p for p in self.phones if p.value != phone]

    def edit_phone(self, old_phone: str, new_phone: str) -> None:
        """
        Замінити існуючий номер телефону на новий.

        Args:
            old_phone (str): Старий номер.
            new_phone (str): Новий номер (10 цифр).

        Raises:
            ValueError: Якщо старий номер не знайдено.
        """
        # Знайти телефон у списку
        found = self.find_phone(old_phone)
        if not found:
            raise ValueError(f"Phone {old_phone} not found.")
        # Замінити старий номер на новий
        self.remove_phone(old_phone)
        self.add_phone(new_phone)

    def find_phone(self, phone: str) -> Phone | None:
        """
        Знайти телефон у записі.

        Args:
            phone (str): Номер телефону для пошуку.

        Returns:
            Phone | None: Об'єкт Phone або None якщо не знайдено.
        """
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def add_birthday(self, birthday: str) -> None:
        """
        Додати дату народження до запису.

        Args:
            birthday (str): Дата у форматі ДД.ММ.РРРР.
        """
        self.birthday = Birthday(birthday)

    def __str__(self) -> str:
        # Зібрати всі телефони у рядок
        phones_str = ", ".join(str(p) for p in self.phones)
        # Підготувати рядок з днем народження
        birthday_str = str(self.birthday.value) if self.birthday else "N/A"
        return f"Contact name: {self.name}, phones: {phones_str}, birthday: {birthday_str}"


class AddressBook(UserDict):
    """Адресна книга — колекція записів контактів."""

    def add_record(self, record: Record) -> None:
        """
        Додати запис до адресної книги.

        Args:
            record (Record): Запис контакту.
        """
        self.data[record.name.value] = record

    def find(self, name: str) -> Record | None:
        """
        Знайти запис за іменем.

        Args:
            name (str): Ім'я контакту.

        Returns:
            Record | None: Запис або None якщо не знайдено.
        """
        return self.data.get(name)

    def delete(self, name: str) -> None:
        """
        Видалити запис за іменем.

        Args:
            name (str): Ім'я контакту для видалення.
        """
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self) -> list[dict]:
        """
        Отримати список контактів з днями народження на наступні 7 днів.

        Returns:
            list[dict]: Список словників {name, congratulation_date}.
        """
        today = date.today()
        # Визначити кінець вікна — сьогодні + 7 днів
        end_date = today + timedelta(days=7)
        upcoming = []

        for record in self.data.values():
            # Пропустити контакти без дня народження
            if not record.birthday:
                continue

            birthday = record.birthday.value
            # Перенести день народження на поточний рік
            try:
                this_year_birthday = birthday.replace(year=today.year)
            except ValueError:
                # 29 лютого у невисокосний рік — пропустити
                continue

            # Якщо день народження вже минув цього року — взяти наступного
            if this_year_birthday < today:
                try:
                    this_year_birthday = birthday.replace(year=today.year + 1)
                except ValueError:
                    continue

            # Перевірити чи потрапляє у вікно 7 днів
            if today <= this_year_birthday <= end_date:
                # Перенести вітання на понеділок якщо вихідний
                congratulation_date = this_year_birthday
                if congratulation_date.weekday() == 5:
                    congratulation_date += timedelta(days=2)
                elif congratulation_date.weekday() == 6:
                    congratulation_date += timedelta(days=1)

                upcoming.append({
                    "name": record.name.value,
                    "congratulation_date": congratulation_date.strftime("%d.%m.%Y"),
                })

        return upcoming


def save_data(book: AddressBook, filename: str = "addressbook.pkl") -> None:
    """
    Зберегти адресну книгу у файл за допомогою pickle.

    Args:
        book (AddressBook): Адресна книга для збереження.
        filename (str): Ім'я файлу. За замовчуванням "addressbook.pkl".
    """
    with open(filename, "wb") as f:
        pickle.dump(book, f)


def load_data(filename: str = "addressbook.pkl") -> AddressBook:
    """
    Завантажити адресну книгу з файлу.

    Args:
        filename (str): Ім'я файлу. За замовчуванням "addressbook.pkl".

    Returns:
        AddressBook: Завантажена книга або порожня якщо файл не знайдено.
    """
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        # Повернути нову порожню книгу якщо файл не існує
        return AddressBook()


def input_error(func: Callable) -> Callable:
    """
    Декоратор для обробки типових помилок введення.

    Args:
        func (Callable): Функція-обробник команди.

    Returns:
        Callable: Обгорнута функція з обробкою помилок.
    """
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyError:
            return "Contact not found."
        except ValueError as e:
            return str(e)
        except IndexError:
            return "Not enough arguments."
    return wrapper


def parse_input(user_input: str) -> tuple[str, list[str]]:
    """
    Розбити рядок введення на команду та аргументи.

    Args:
        user_input (str): Рядок, введений користувачем.

    Returns:
        tuple[str, list[str]]: Команда (нижній регістр) та список аргументів.
    """
    # Розбити рядок на частини та взяти команду і аргументи
    parts = user_input.strip().split()
    command = parts[0].lower()
    args = parts[1:]
    return command, args


@input_error
def add_contact(args: list[str], book: AddressBook) -> str:
    """
    Додати новий контакт або оновити існуючий.
    Команда: add [ім'я] [телефон]

    Args:
        args (list[str]): Список аргументів — ім'я та телефон.
        book (AddressBook): Адресна книга.

    Returns:
        str: Повідомлення про результат.
    """
    # Отримати ім'я та телефон з аргументів
    name, phone, *_ = args
    record = book.find(name)
    if record is None:
        # Створити новий запис якщо контакт не існує
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    else:
        message = "Contact updated."
    # Додати телефон до запису
    record.add_phone(phone)
    return message


@input_error
def change_contact(args: list[str], book: AddressBook) -> str:
    """
    Змінити існуючий номер телефону контакту.
    Команда: change [ім'я] [старий телефон] [новий телефон]

    Args:
        args (list[str]): Ім'я, старий та новий телефон.
        book (AddressBook): Адресна книга.

    Returns:
        str: Повідомлення про результат.
    """
    name, old_phone, new_phone, *_ = args
    # Знайти запис у книзі
    record = book.find(name)
    if not record:
        return "Contact not found."
    # Замінити телефон
    record.edit_phone(old_phone, new_phone)
    return "Contact updated."


@input_error
def show_phone(args: list[str], book: AddressBook) -> str:
    """
    Показати телефони контакту.
    Команда: phone [ім'я]

    Args:
        args (list[str]): Список з іменем контакту.
        book (AddressBook): Адресна книга.

    Returns:
        str: Рядок з телефонами або повідомлення про помилку.
    """
    name, *_ = args
    # Знайти запис і повернути телефони
    record = book.find(name)
    if not record:
        return "Contact not found."
    phones = ", ".join(str(p) for p in record.phones)
    return f"{name}: {phones}"


@input_error
def show_all(book: AddressBook) -> str:
    """
    Показати всі контакти адресної книги.
    Команда: all

    Args:
        book (AddressBook): Адресна книга.

    Returns:
        str: Всі контакти або повідомлення що книга порожня.
    """
    if not book.data:
        return "No contacts saved."
    # Зібрати всі записи у один рядок
    return "\n".join(str(record) for record in book.data.values())


@input_error
def add_birthday(args: list[str], book: AddressBook) -> str:
    """
    Додати день народження до контакту.
    Команда: add-birthday [ім'я] [ДД.ММ.РРРР]

    Args:
        args (list[str]): Ім'я та дата у форматі ДД.ММ.РРРР.
        book (AddressBook): Адресна книга.

    Returns:
        str: Повідомлення про результат.
    """
    name, birthday, *_ = args
    # Знайти контакт у книзі
    record = book.find(name)
    if not record:
        return "Contact not found."
    # Додати день народження
    record.add_birthday(birthday)
    return "Birthday added."


@input_error
def show_birthday(args: list[str], book: AddressBook) -> str:
    """
    Показати день народження контакту.
    Команда: show-birthday [ім'я]

    Args:
        args (list[str]): Ім'я контакту.
        book (AddressBook): Адресна книга.

    Returns:
        str: День народження або повідомлення про відсутність.
    """
    name, *_ = args
    record = book.find(name)
    if not record:
        return "Contact not found."
    # Перевірити чи є день народження
    if not record.birthday:
        return f"{name} has no birthday set."
    return f"{name}: {record.birthday.value}"


@input_error
def birthdays(args: list[str], book: AddressBook) -> str:
    """
    Показати контакти з днями народження на наступні 7 днів.
    Команда: birthdays

    Args:
        args (list[str]): Не використовується.
        book (AddressBook): Адресна книга.

    Returns:
        str: Список майбутніх іменинників або повідомлення про відсутність.
    """
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No birthdays in the next 7 days."
    # Зібрати список іменинників у рядок
    lines = [f"{item['name']}: {item['congratulation_date']}" for item in upcoming]
    return "\n".join(lines)


def main() -> None:
    """
    Запустити головний цикл роботи бота-помічника.
    Завантажує адресну книгу при старті та зберігає при виході.
    """
    # Завантажити збережену книгу або створити нову
    book = load_data()

    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")

        # Захистити програму від порожнього вводу
        if not user_input.strip():
            continue

        # Розібрати ввід на команду та аргументи
        command, args = parse_input(user_input)

        # Обробити команди виходу
        if command in ["close", "exit"]:
            # Зберегти книгу перед виходом
            save_data(book)
            print("Good bye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phone(args, book))
        elif command == "all":
            print(show_all(book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            print(birthdays(args, book))
        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
