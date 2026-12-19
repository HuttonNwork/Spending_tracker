from models.merchant import Merchant
import repositories.merchant_repository as merchant_repository

from models.tag import Tag
import repositories.tag_repository as tag_repository

from models.transaction import Transaction
import repositories.transaction_repository as transaction_repository

import repositories.budget_repository as budget_repository

from datetime import date

# Seeds the database with example data. Run with: python3 console.py

budget_repository.delete_all()
transaction_repository.delete_all()
merchant_repository.delete_all()
tag_repository.delete_all()


# Create merchants
Amazon = Merchant("Amazon")
merchant_repository.save(Amazon)
Apple = Merchant("Apple")
merchant_repository.save(Apple)
Deliveroo = Merchant("Deliveroo")
merchant_repository.save(Deliveroo)
Natwest_Bank = Merchant("Natwest Bank")
merchant_repository.save(Natwest_Bank)
Puregym = Merchant("Puregym")
merchant_repository.save(Puregym)
Starbucks = Merchant("Starbucks")
merchant_repository.save(Starbucks)
Tesco = Merchant("Tesco")
merchant_repository.save(Tesco)
Virgin = Merchant("Virgin")
merchant_repository.save(Virgin)
WHSmith = Merchant("WHSmith")
merchant_repository.save(WHSmith)

#Create tags
Housing = Tag("Housing")
tag_repository.save(Housing)
Groceries = Tag("Groceries")
tag_repository.save(Groceries)
Entertainment = Tag("Entertainment")
tag_repository.save(Entertainment)
Transportation = Tag("Transportation")
tag_repository.save(Transportation)
Health = Tag("Health")
tag_repository.save(Health)
Pets = Tag("Pets")
tag_repository.save(Pets)
Gifts = Tag("Gifts")
tag_repository.save(Gifts)
Utilities = Tag("Utilities")
tag_repository.save(Utilities)
Take_aways = Tag("Take Aways")
tag_repository.save(Take_aways)

#Create transaction
mortgage_Mar_23 = Transaction(663.35,Natwest_Bank,Housing,date(2023,3,3))
transaction_repository.save(mortgage_Mar_23)
gym_Mar_23 = Transaction(14.99,Puregym,Health,date(2023,3,31))
transaction_repository.save(gym_Mar_23)
take_out = Transaction(14.80,Deliveroo,Take_aways,date(2023,3,15))
transaction_repository.save(take_out)
internet = Transaction(48.49,Virgin,Utilities,date(2023,3,3))
transaction_repository.save(internet)
grocery_shop = Transaction(50.94,Tesco,Groceries,date(2023,3,6))
transaction_repository.save(grocery_shop)
coffee = Transaction(3.45,Starbucks,Take_aways,date(2023,3,20))
transaction_repository.save(coffee)
book = Transaction(12.99,WHSmith,Gifts,date(2023,3,24))
transaction_repository.save(book)
mortgage_Apr_23 = Transaction(663.35,Natwest_Bank,Housing,date(2023,4,3))
transaction_repository.save(mortgage_Apr_23)
gym_Apr_23 = Transaction(14.99,Puregym,Health,date(2023,4,30))
transaction_repository.save(gym_Apr_23)
weekly_shop = Transaction(62.10,Tesco,Groceries,date(2023,4,8))
transaction_repository.save(weekly_shop)
second_shop = Transaction(44.75,Tesco,Groceries,date(2023,4,15))
transaction_repository.save(second_shop)
friday_takeaway = Transaction(27.60,Deliveroo,Take_aways,date(2023,4,14))
transaction_repository.save(friday_takeaway)
headphones = Transaction(89.00,Amazon,Entertainment,date(2023,4,11))
transaction_repository.save(headphones)
icloud = Transaction(2.99,Apple,Utilities,date(2023,4,1))
transaction_repository.save(icloud)

#Set monthly budgets
budget_repository.set_limit(Housing.id, 700)
budget_repository.set_limit(Groceries.id, 120)
budget_repository.set_limit(Take_aways.id, 25)
budget_repository.set_limit(Entertainment.id, 60)
