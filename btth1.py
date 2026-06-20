from abc import ABC, abstractmethod

class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name):
        self.account_number = account_number
        self.owner_name = owner_name
        self.__balance = 0

    @property
    def balance(self):
        return self.__balance

    def _set_balance(self, amount):
        self.__balance = amount

    @property
    def owner_name(self):
        return self.__owner_name

    @owner_name.setter
    def owner_name(self, value):
        self.__owner_name = " ".join(value.strip().upper().split())

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, owner_name, interest_rate):
        super().__init__(account_number, owner_name)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        fee = amount * 0.02
        total = amount + fee

        if total > self.balance:
            print("Không đủ số dư!")
            return False

        self._set_balance(self.balance - total)

        print("Rút tiền thành công!")
        print(f"Số tiền rút: {amount:,.0f} VND")
        print(f"Phí phạt rút trước hạn (2%): {fee:,.0f} VND")
        print(f"Số dư còn lại: {self.balance:,.0f} VND")
        return True

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._set_balance(self.balance + interest)

        print("--- TÍNH LÃI ĐỊNH KỲ ---")
        print(f"Số dư trước tính lãi: {(self.balance - interest):,.0f} VND")
        print(f"Lãi suất năm: {self.interest_rate * 100}%")
        print(f"Tiền lãi nhận được: +{interest:,.0f} VND")
        print(f"Số dư mới sau khi cộng lãi: {self.balance:,.0f} VND")


class CreditAccount(BaseAccount):
    def __init__(self, account_number, owner_name, credit_limit):
        super().__init__(account_number, owner_name)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        if self.balance - amount < -self.credit_limit:
            print("Vượt quá hạn mức thấu chi cho phép")
            return False

        self._set_balance(self.balance - amount)

        print("Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
        print(f"Số tiền rút: {amount:,.0f} VND")
        print(f"Số dư hiện tại: {self.balance:,.0f} VND")
        return True


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5000000:
            cashback = amount * 0.01
            self.deposit(cashback)

            print(
                f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!"
            )


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    pass


class VNPayGateway:
    def execute_pay(self, account, amount):
        print(
            f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}..."
        )
        account.withdraw(amount)


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(
            f"[Hệ thống Viettel Money]: Đang kết nối tới tài khoản {account.account_number}..."
        )
        account.withdraw(amount)


def process_payment(payment_gateway, account, amount):
    try:
        payment_gateway.execute_pay(account, amount)

        print("Xác thực thanh toán bằng Duck Typing thành công!")
        print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
        print(f"Số dư mới: {account.balance:,.0f} VND.")
    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")


accounts = []
current_account = None

while True:
    print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
    print("1. Mở tài khoản mới")
    print("2. Xem thông tin & Kiểm tra MRO")
    print("3. Giao dịch Nạp / Rút tiền")
    print("4. Áp dụng lãi suất")
    print("5. Gộp tài khoản & So sánh")
    print("6. Thanh toán hóa đơn")
    print("7. Thoát")

    choice = input("Chọn chức năng (1-7): ")

    if choice == "1":
        print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
        print("1. Savings Account")
        print("2. Credit Account")
        print("3. Hybrid Account")

        acc_type = input("Chọn loại tài khoản (1-3): ")

        account_number = input("Nhập số tài khoản 10 chữ số: ")

        if not BaseAccount.validate_account_number(account_number):
            print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
            continue

        owner_name = input("Nhập tên chủ tài khoản: ")

        if acc_type == "1":
            interest_rate = float(input("Nhập lãi suất năm: "))
            account = SavingsAccount(
                account_number,
                owner_name,
                interest_rate
            )

        elif acc_type == "2":
            credit_limit = float(input("Nhập hạn mức tín dụng: "))
            account = CreditAccount(
                account_number,
                owner_name,
                credit_limit
            )

        elif acc_type == "3":
            interest_rate = float(input("Nhập lãi suất năm: "))
            account = HybridAccount(
                account_number,
                owner_name,
                interest_rate
            )

        else:
            print("Lựa chọn không hợp lệ!")
            continue

        accounts.append(account)
        current_account = account

        print("Mở tài khoản thành công!")
        print("Chủ tài khoản:", account.owner_name)

    elif choice == "2":
        if current_account is None:
            print(
                "Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản trước."
            )
            continue

        print("\n--- THÔNG TIN TÀI KHOẢN ---")
        print("Loại tài khoản:", type(current_account).__name__)
        print("Ngân hàng:", current_account.bank_name)
        print("Số tài khoản:", current_account.account_number)
        print("Chủ tài khoản:", current_account.owner_name)
        print(f"Số dư: {current_account.balance:,.0f} VND")

        if isinstance(current_account, SavingsAccount):
            print(
                f"Lãi suất: {current_account.interest_rate * 100}% / năm"
            )

        if isinstance(current_account, CreditAccount):
            print(
                f"Hạn mức tín dụng: {current_account.credit_limit:,.0f} VND"
            )

        print("\nMRO:")
        for cls in current_account.__class__.mro():
            print(cls.__name__)

    elif choice == "3":
        if current_account is None:
            print("Chưa có tài khoản!")
            continue

        print("1. Nạp tiền")
        print("2. Rút tiền")

        transaction = input("Chọn giao dịch: ")
        amount = float(input("Nhập số tiền: "))

        if transaction == "1":
            current_account.deposit(amount)

            if isinstance(current_account, HybridAccount):
                current_account.cashback_reward(amount)

            print("Nạp tiền thành công!")
            print(f"Số dư mới: {current_account.balance:,.0f} VND")

        elif transaction == "2":
            current_account.withdraw(amount)

    elif choice == "4":
        if current_account is None:
            print("Chưa có tài khoản!")
            continue

        if isinstance(current_account, SavingsAccount):
            current_account.apply_interest()
        else:
            print("Tài khoản này không hỗ trợ tính lãi.")

    elif choice == "5":
        if len(accounts) < 2:
            print("Cần ít nhất 2 tài khoản.")
            continue

        print("\nDanh sách tài khoản:")
        for i, acc in enumerate(accounts):
            print(
                f"{i + 1}. {acc.owner_name} - {acc.account_number} - {acc.balance:,.0f}"
            )

        index = int(input("Chọn tài khoản đối ứng: ")) - 1

        if accounts[index] == current_account:
            print("Không thể chọn chính mình.")
            continue

        other = accounts[index]

        if current_account < other:
            print(
                "Số dư tài khoản hiện tại NHỎ HƠN số dư tài khoản đối ứng."
            )
        else:
            print(
                "Số dư tài khoản hiện tại LỚN HƠN hoặc BẰNG tài khoản đối ứng."
            )

        print(
            f"Tổng số dư hai tài khoản: {(current_account + other):,.0f} VND"
        )

    elif choice == "6":
        if current_account is None:
            print("Chưa có tài khoản!")
            continue

        print("1. VNPay")
        print("2. Viettel Money")

        gateway_choice = input("Chọn cổng thanh toán: ")
        amount = float(input("Nhập số tiền hóa đơn: "))

        if gateway_choice == "1":
            gateway = VNPayGateway()
        elif gateway_choice == "2":
            gateway = ViettelMoneyGateway()
        else:
            gateway = object()

        process_payment(gateway, current_account, amount)

    elif choice == "7":
        print(
            "Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!"
        )
        break

    else:
        print("Lựa chọn không hợp lệ!")