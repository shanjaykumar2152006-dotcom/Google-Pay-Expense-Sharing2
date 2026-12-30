# Google Pay Expense Sharing System

## About this project

I made this project to practise Python using a situation many people know: friends go out together, one person pays the bill, and later everyone has to work out who owes what.

The program keeps track of group expenses, calculates each person's share and shows the balances. It can also suggest how the group can settle the amounts. The project is inspired by the expense-sharing idea in payment apps, but it is a standalone Python program. It does not connect to Google Pay or make real payments.

## What it does

- Keeps a list of group members.
- Records expenses and the person who paid.
- Splits an expense equally among selected participants.
- Supports weighted splitting when members contribute in different proportions.
- Records refunds and settlement payments.
- Calculates who should receive money and who still needs to pay.
- Displays results using tables and charts.
- Saves report information as CSV files.

## Tools used

- Python
- Pandas
- NumPy
- Matplotlib

## How the calculation works

For an equal split, the program divides the expense by the number of participants.

For a weighted split, each person's share is based on their weight:

`share = expense amount * person's weight / total participant weights`

The program compares the amount each person paid with the share assigned to them. A positive balance means that person should receive money. A negative balance means that person needs to pay.

## How to run

1. Install Python 3.
2. Open a terminal in the folder containing `expense_sharing.py`.
3. Install the libraries:

   ```bash
   python -m pip install pandas numpy matplotlib
   ```

4. Run the program:

   ```bash
   python expense_sharing.py
   ```

The current script starts with a demonstration example and uses sample expenses to show the calculations and reports.

## Files

- `expense_sharing.py` – the main Python program.
- `README.md` – project information and run instructions.
- `project_report.pdf` – written explanation of the project.
- `requirements.txt` – list of Python libraries.

## What I learned

While working on this project, I practised using Python classes, lists and dictionaries to store expense details. I also used Pandas to organise data and Matplotlib to display results as charts. The balance calculation helped me understand why the amount paid by a person can be different from that person's actual share.

## Current limitations

This is a small command-line project for learning and demonstration. It does not make UPI or bank transfers and is not connected to the real Google Pay service. The current version uses sample data and does not include a database or graphical interface.

## Future improvements

I would like to add a simple user interface, save group information between runs and allow users to import expense details from a CSV file.

## Conclusion

This project helped me apply Python to a familiar money-sharing problem. The current version demonstrates expense splitting, balance calculation, settlement suggestions and basic data visualisation.
