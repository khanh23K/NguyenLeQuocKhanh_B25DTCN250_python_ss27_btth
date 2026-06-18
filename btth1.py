import os
from abc import ABC, abstractmethod

class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        print(f"Xác thực thanh toán bằng Duck Typing thành công!")
        print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,} VND.")
        print(f"Số dư mới: {account.balance:,} VND.")


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống Viettel Money]: Đang xử lý giao dịch cho tài khoản {account.account_number}...")
        account.withdraw(amount)
        print(f"Xác thực thanh toán bằng Duck Typing thành công!")
        print(f"Hóa đơn trị giá {amount:,} VND đã được thanh toán qua Viettel Money.")
        print(f"Số dư hiện tại: {account.balance:,} VND.")


class InvalidGateway:
    def do_something_else(self):
        pass

class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0):
        if not self.validate_account_number(account_number):
            raise ValueError("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        
        self._account_number = account_number
        # Gọi setter để chuẩn hóa tên
        self.account_holder = account_holder
        # Đóng gói nghiêm ngặt số dư ẩn
        self.__balance = float(initial_balance)

    @property
    def account_number(self):
        return self._account_number

    @property
    def account_holder(self):
        return self._account_holder

    @account_holder.setter
    def account_holder(self, value: str):
        self._account_holder = " ".join(value.strip().upper().split())

    @property
    def balance(self):
        return self.__balance

    def _update_balance(self, amount: float):
        self.__balance = amount

    @abstractmethod
    def deposit(self, amount: float):
        pass

    @abstractmethod
    def withdraw(self, amount: float):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        return isinstance(account_number, str) and account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name: str):
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    def __init__(self, account_number: str, account_holder: str, interest_rate: float, initial_balance: float = 0.0):
        super().__init__(account_number, account_holder, initial_balance)
        self.interest_rate = float(interest_rate)

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")
        new_bal = self.balance + amount
        self._update_balance(new_bal)

    def withdraw(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")
        
        penalty_fee = amount * 0.02
        total_deduction = amount + penalty_fee
        
        if self.balance < total_deduction:
            raise ValueError(f"Không đủ số dư. Cần {total_deduction:,} VND (bao gồm 2% phí phạt rút trước hạn).")
        
        self._update_balance(self.balance - total_deduction)
        return penalty_fee

    def apply_interest(self):
        interest_earned = self.balance * self.interest_rate
        self._update_balance(self.balance + interest_earned)
        return interest_earned


class CreditAccount(BaseAccount):
    def __init__(self, account_number: str, account_holder: str, credit_limit: float, initial_balance: float = 0.0):
        super().__init__(account_number, account_holder, initial_balance)
        self.credit_limit = float(credit_limit)

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")
        self._update_balance(self.balance + amount)

    def withdraw(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")
        
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Giao dịch bị từ chối! Vượt quá hạn mức thấu chi cho phép.")
        
        self._update_balance(self.balance - amount)


class DigitalPremiumMixin:
    def cashback_reward(self, amount: float) -> float:
        if amount > 5000000:
            return amount * 0.01
        return 0.0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number: str, account_holder: str, interest_rate: float, initial_balance: float = 0.0):
        super().__init__(account_number, account_holder, interest_rate, initial_balance)

    def deposit(self, amount: float):
        super().deposit(amount)
        
        cashback = self.cashback_reward(amount)
        if cashback > 0:
            self._update_balance(self.balance + cashback)
            return cashback
        return 0.0

def process_payment(payment_gateway, account, amount):
    if not hasattr(payment_gateway, 'execute_pay') or not callable(getattr(payment_gateway, 'execute_pay')):
        raise AttributeError("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")
    payment_gateway.execute_pay(account, amount)


def main():
    accounts = []
    current_account = None

    dummy_acc = SavingsAccount("0987654321", "TRAN THI BINH", 0.05, 15000000)
    accounts.append(dummy_acc)

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")
        
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tín dụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")
            type_choice = input("Chọn loại tài khoản (1-3): ").strip()
            
            acc_num = input("Nhập số tài khoản 10 chữ số: ").strip()
            if not BaseAccount.validate_account_number(acc_num):
                print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                continue
                
            name = input("Nhập tên chủ tài khoản: ")
            
            try:
                if type_choice == "1":
                    rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
                    current_account = SavingsAccount(acc_num, name, rate, 10000000) 
                    print(f"\nMở tài khoản Tiết kiệm thành công!\nChủ tài khoản: {current_account.account_holder}")
                elif type_choice == "2":
                    limit = float(input("Nhập hạn mức tín dụng (ví dụ 20000000): "))
                    current_account = CreditAccount(acc_num, name, limit, 0.0) 
                    print(f"\nMở tài khoản Tín dụng thành công!\nChủ tài khoản: {current_account.account_holder}")
                elif type_choice == "3":
                    rate = float(input("Nhập lãi suất năm (ví dụ 0.06): "))
                    current_account = HybridAccount(acc_num, name, rate, 10000000) 
                    print(f"\nMở tài khoản Đa năng Hybrid thành công!\nChủ tài khoản: {current_account.account_holder}")
                else:
                    print("Lựa chọn loại tài khoản không hợp lệ.")
                    continue
                
                accounts.append(current_account)
            except Exception as e:
                print(f"Lỗi khởi tạo: {e}")

        elif choice == "2":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            
            print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            print(f"Loại tài khoản: {type(current_account).__name__}")
            print(f"Ngân hàng: {current_account.bank_name}")
            print(f"Số tài khoản: {current_account.account_number}")
            print(f"Chủ tài khoản: {current_account.account_holder}")
            print(f"Số dư: {current_account.balance:,} VND")
            
            if hasattr(current_account, 'interest_rate'):
                print(f"Lãi suất: {current_account.interest_rate * 100}% / năm")
            if hasattr(current_account, 'credit_limit'):
                print(f"Hạn mức tín dụng: {current_account.credit_limit:,} VND")
                
            print("\n--- THỨ TỰ KẾ THỪA (MRO) ---")
            for idx, cls in enumerate(type(current_account).__mro__, 1):
                print(f" {idx}. {cls.__name__}")

        elif choice == "3":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            
            print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
            print("1. Nạp tiền")
            print("2. Rút tiền")
            tx_type = input("Chọn giao dịch (1-2): ").strip()
            
            try:
                amount = float(input("Nhập số tiền giao dịch: "))
                if tx_type == "1":
                    cashback = 0.0
                    if isinstance(current_account, HybridAccount):
                        cashback = current_account.deposit(amount)
                    else:
                        current_account.deposit(amount)
                        
                    print("Nạp tiền thành công!")
                    if cashback and cashback > 0:
                        print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,} VND) vào tài khoản!")
                    print(f"Số dư mới: {current_account.balance:,} VND")
                    
                elif tx_type == "2":
                    if isinstance(current_account, SavingsAccount):
                        fee = current_account.withdraw(amount)
                        print("Rút tiền thành công!")
                        print(f"Số tiền rút: {amount:,} VND")
                        print(f"Phí phạt rút trước hạn (2%): {fee:,} VND")
                    elif isinstance(current_account, CreditAccount):
                        current_account.withdraw(amount)
                        print("Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
                        print(f"Số tiền rút: {amount:,} VND")
                    else:
                        current_account.withdraw(amount)
                        print(f"Rút tiền thành công! Số tiền: {amount:,} VND")
                        
                    print(f"Số dư còn lại: {current_account.balance:,} VND")
                else:
                    print("Lựa chọn không hợp lệ.")
            except Exception as e:
                print(f"Giao dịch thất bại: {e}")

        elif choice == "4":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            
            if not hasattr(current_account, 'apply_interest'):
                print("Tính năng không hỗ trợ cho loại tài khoản này.")
                continue
                
            print("\n--- TÌNH LÃI ĐỊNH KỲ ---")
            print(f"Số dư trước tính lãi: {current_account.balance:,} VND")
            print(f"Lãi suất năm: {current_account.interest_rate * 100}%")
            interest = current_account.apply_interest()
            print(f"Tiền lãi nhận được: +{interest:,} VND")
            print(f"Số dư mới sau khi cộng lãi: {current_account.balance:,} VND")

        elif choice == "5":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            
            print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(f"Tài khoản hiện tại (A): {current_account.account_holder} (Số dư: {current_account.balance:,} VND)")
            print(f"Tài khoản đối ứng trong hệ thống (B): {dummy_acc.account_holder} (Số dư: {dummy_acc.balance:,} VND, STK: {dummy_acc.account_number})")
            
            is_less = current_account < dummy_acc
            comparison_str = "NHỎ HƠN" if is_less else "LỚN HƠN HOẶC BẰNG"
            print(f"[Kết quả So sánh (__lt__)]: Số dư tài khoản A {comparison_str} số dư tài khoản B.")
            
            total_sum = current_account + dummy_acc
            print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total_sum:,} VND.")
            
            print("\n[Kiểm tra Edge Case 3]: Thử cộng tài khoản với một chuỗi String...")
            try:
                result = current_account + "Một chuỗi dữ liệu rác"
            except TypeError:
                print("-> Bẫy thành công: Hệ thống từ chối thực hiện phép cộng với sai kiểu dữ liệu (TypeError).")

        elif choice == "6":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
                
            print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
            print("1. Thanh toán qua VNPay")
            print("2. Thanh toán qua Viettel Money")
            print("3. Test Cổng thanh toán lỗi (Edge Case 4)")
            gw_choice = input("Chọn cổng thanh toán (1-3): ").strip()
            
            if gw_choice == "1":
                gateway = VNPayGateway()
            elif gw_choice == "2":
                gateway = ViettelMoneyGateway()
            elif gw_choice == "3":
                gateway = InvalidGateway()
            else:
                print("Cổng thanh toán không hợp lệ.")
                continue
                
            try:
                bill_amount = float(input("Nhập số tiền hóa đơn: "))
                process_payment(gateway, current_account, bill_amount)
            except Exception as e:
                print(f"Lỗi: {e}")

        elif choice == "7":
            print("\nCảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn lại từ 1-7.")

print("[Kiểm tra Edge Case 1]: Thử khởi tạo trực tiếp lớp trừu tượng BaseAccount...")
try:
    abstract_instance = BaseAccount("1111111111", "DUMMY")
except TypeError as e:
    print(f"-> Bẫy thành công: Khởi tạo thất bại. Chi tiết lỗi: {e}\n")

if __name__ == "__main__":
    main()