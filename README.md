Google Pay-Inspired Expense Sharing System
A Python command-line project that helps a group record shared expenses, calculate each member's share, view net balances, and generate suggested settlements.
Features
- Add group members.
- Record expenses paid by a member.
- Split expenses equally among selected participants or all members.
- Apply weighted expense splitting.
- Record refunds.
- Record settlement payments.
- View expense details, member balances, and suggested settlements.
- Export CSV reports for expense details, balances, and settlements.
- Generate charts for member expense shares and net balances.
Technologies
- Python 3
- Pandas
- NumPy
- Matplotlib
Repository files
- expense_sharing.py — main application.
- requirements.txt — third-party Python dependencies.
- project_report.pdf — project documentation and methodology.
- README.md — project overview and setup instructions.
Installation
1. Install Python 3.
2. Download or clone this repository.
3. Open a terminal in the project folder.
4. Install dependencies:
   python -m pip install -r requirements.txt
Run
python expense_sharing.py
The current source file is configured to run its demonstration scenario by default (RUN_DEMO = True).

To enter your own group and expenses interactively, open expense_sharing.py and change:
RUN_DEMO = True
to:
RUN_DEMO = False
Save the file and run it again.
Interactive menu
The interactive mode supports:
1. Add equal-split expense.
2. Add weighted-split expense.
3. Add refund.
4. Record a settlement payment.
5. View report and settlement suggestions.
6. Export CSV reports and charts.
7. Exit.
Generated output
When the report/export options are used, the program can create:
- expense_sharing_details.csv
- expense_sharing_balances.csv
- expense_sharing_settlements.csv
- expense_sharing_member_shares.png
- expense_sharing_net_balances.png
These files are generated when the corresponding application functions are run; they are not required to be committed before running the project.
Expense calculation approach
For an equal split, the expense amount is divided equally among the selected participants. For a weighted split, each participant's share is proportional to their assigned weight:

participant share = total amount × participant weight / sum of participant weights

A member's net balance compares the amount they paid with the share assigned to them, adjusted for recorded refunds and settlement payments. A positive balance indicates that the member should receive money; a negative balance indicates that the member owes money.
Limitations
- This is a Python demonstration/command-line application, not an actual Google Pay integration.
- It does not initiate real UPI or bank transfers.
- The current program does not load expenses from an external CSV file; its interactive mode accepts entries through the terminal.
- Data is held during the program run; persistent database storage is not included.
Future enhancements
- Add CSV import and stronger data validation.
- Add a graphical user interface or web interface.
- Store groups and transactions in a database.
- Add automated unit tests and downloadable user reports.
- Integrate a payment provider only through secure, authorized APIs.
Author
Project developed as a Python data science / expense-sharing project.
