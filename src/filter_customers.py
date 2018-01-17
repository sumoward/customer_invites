#!/usr/bin/env python3
import json
from math import radians, cos, sin, asin, sqrt
from operator import itemgetter
import sys


def within_limit(line, limit):
    """
    Checks the customer coordinates against that of the office to verify they are within the set limit
    :param line: Json
    :return: Bool
    """
    # office coordinates in radians
    lon_office = radians(-6.257664)
    lat_office = radians(53.339428)
    # radians requires our values are floats therefore we convert from the string
    lon_customer = float(line["longitude"])
    lat_customer = float(line["latitude"])
    # convert customer degrees to radians
    lon_customer, lat_customer = map(radians, [lon_customer, lat_customer])
    dlon = lon_customer - lon_office
    dlat = lat_customer - lat_office
    a = sin(dlat / 2) ** 2 + cos(lat_office) * cos(lat_customer) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(a))
    # Radius of earth in kilometers is 6371
    km = 6371 * c
    return km <= limit


def run_filter(limit, filepath):
    """
    Imports a list of customers and prints out those who are witythin the filter limit
    """
    results = []
    # catch filepath errors
    try:
        with open(filepath) as inputfile:
            for line in inputfile:
                # convert the text format to json
                line = json.loads(line)
                if within_limit(line, limit):
                    results.append({'name': line['name'], 'user_id': line['user_id']})
    except IOError:
        print(' Sorry {0} is not a valid path'.format(filepath))

    sorted_results = sorted(results, key=itemgetter('user_id'))
    for result in sorted_results:
        print('User ID: {0} Name : {1}'.format(str(result['user_id']), result['name']))


if __name__ == "__main__":
    # default values
    limit = 100
    filepath = '../data/gistfile1.txt'

    if len(sys.argv) == 2:
        try:
            limit = int(sys.argv[1])
        except IOError:
            print(' Sorry {0} is not a valid limit'.format(sys.argv[1]))
    if len(sys.argv) == 3:
        filepath = sys.argv[2]

    run_filter(limit, filepath)
