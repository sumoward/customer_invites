
We have some customer records in a text file (customers.json) -- one customer per line, JSON-encoded. We want to invite any customer within 100km of our Dublin office for some food and drinks on us. Write a program that will read the full list of customers and output the names and user ids of matching customers (within 100km), sorted by User ID (ascending).
You can use the first formula from this Wikipedia article to calculate distance. Don't forget, you'll need to convert degrees to radians.
The GPS coordinates for our Dublin office are 53.339428, -6.257664.
You can find the Customer list here.

The command:

	python filter_customer.py

will be sufficient to run the script with a default limit of 100 km and the default customer file(../data/gistfile1.txt}.

	python filter_customer.py LIMIT PATH

will also work


To change the limit to 200 for example run :

	python filter_customer.py 200


To change the path to ''../data/gistfile2.txt' for example run :

	python filter_customer.py  100 '../data/gistfile2.txt