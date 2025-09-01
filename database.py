import datetime , csv
from IPython.display import clear_output

"""
Global Use

These functions are used by all scripts in the music rental system, 
hence global use. Note: One or two scripts may not use these functions.

Functions:
    - displayresult(divider, count, line):
    Displays results for identified songs exclusively in musicinfo.txt.
    This function is used by all but musicRent scripts. 

    - readfiles(file_path):
    Responsible for reading out a list of songs and rentals in both text files.
    It is supplemented by the displayresult function. It skips the first line, as
    there is a header. This function is used by all scripts.

    - numbercount(file_path, value, indexvalue):
    Used to calculate the total number of a specific variable in the main scripts.

    - displaycurrentresults():
    Used by music rent and return scripts to print out a list of rentals from
    the rental.txt file. 
    User can also filter the list by current and returned rentals.
"""
def displayresult(divider , count, line):
    print(
        f"Song {count}:",
        f"\n{divider * 40}",
        f"\nRecord ID: {line[0]}",
        f"\nSong Title:{line[2]}",
        f"\nArtist:{line[1]}", 
        f"\nMedium:{line[3]}", 
        f"\nGenre:{line[4]}",
        f"\nPurchase Date:{line[5]}\n"
    )

def readfiles(file_path):
    with open(file_path , "r") as information:
        return list(csv.reader(information))[1:]

def numbercount(file_path , value , indexvalue):
    count = 0
    for line in readfiles(file_path):
        if line[indexvalue].strip() == value.strip():
            count += 1
    return count

def displaycurrentrentals(output , rentallist , filterlist_value , divider='-'):
    with output:
        clear_output() 
        for count, line in enumerate(rentallist, start=1):
            return_date = line[2].strip()
            if (filterlist_value == "Currently Renting" and return_date) or \
                (filterlist_value == "Returned" and not return_date):
                continue # /\ Filters list by currently rented or returned songs

            if not return_date: # Output replaced if rental.txt return date is blank
                currentstatus = "Currently renting" 
            else: # Otherwise, prints return date
                currentstatus = f"Returned on {return_date}"
            print(
                f"Rent {count}:\n",
                f"\nRental Customer:{line[3]}",
                f"\nRecord ID rented: {line[0]}",
                f"\nRental Date:{line[1]}",
                f"\nCurrent Status: {currentstatus}",
                f"\n{divider * 40}"
            )

"""
musicRent.py

The functions for the Music Rent system. Responsible for reading
and updating data to the rental.txt file. 

Functions:
    - musicRentRead():
    Identifies record IDs from music_info.txt, and the rental.txt file
    where it identifies if a customer has or hasn't rented a song yet.

    - addnewrentalcustomer(rentallist):
    Responsible for adding new rental data to the rental.txt file.
"""
def musicRentRead(file_path):
    musicdata , rentallist = [] , []
    with open("music_info.txt" , "r") as rentmusicdata:
        for row in rentmusicdata.readlines()[1:]:
            musicdata.append(row.strip().split(" , ")[0].strip())
    with open("rental.txt" , "r") as rentaldataread:
        next(rentaldataread)
        for row in rentaldataread:
            rentallist.append(row.strip().split(" , "))
    return rentallist , musicdata

def addnewrentalcustomer(rentallist):
    with open("rental.txt", "a" , newline='') as rentaldatawrite:
        for line in rentallist:
            rentaldatawrite.write(" , ".join(line) + "\n")
    print("Successfully added to rental database")

"""
inventoryPruning.py
"""
def removalprocess(availabledata, i):
    """
    Prunes a song identified for removal by the user.

    Parameters:
        - availabledata (variable):
        The music_info.txt file, where the songs are stored.

        - i (Integer):
        Otherwise the integer, it's the line in the music_info.txt
        file identified for removal.
    """
    availabledata.pop(i)
    with open("music_info.txt", "w" , newline='') as removesong:
        writer = csv.writer(removesong)
        writer.writerow([
            "Record ID "," Artist "," Title "," Medium "," Genre "," Purchase Date"
        ])
        writer.writerows(availabledata)

"""
musicReturn.py

Functions responsible for counting the number of songs, as well as
adding a return date to a customer wishing to return their currently
rented song.

Functions:
    - addreturndate():
    Adds a return date to the customer's rented song they're returning
    in rental.txt. Date is formatted in DD/MM/YYYY (numerical form)

    - csongs():
    Displays songs that are actively rented by the customer, including
    their information. csongs also displays rentals that are missing
    or no longer in the music_info.txt file.
"""
def addreturndate(record_id , return_date=None , customer_id=None):
    updateinfo = [[
        "Record ID "," Rental Date "," Return Date "," Rental Customer "
    ]]
    return_date = return_date or datetime.now().strftime("%d/%m/%Y")

    for line in readfiles("rental.txt"):
        recordfound = line[0].strip() == record_id
        customerfound = line[3].strip() == customer_id
        notreturned = not line[2].strip()

        if recordfound and customerfound and notreturned:
            line[2] = f" {return_date} "
        updateinfo.append(line)
        
    with open("rental.txt" , "w" , newline='') as rentalupdate:
        csv.writer(rentalupdate).writerows(updateinfo)
    print("Song successfully returned by customer\n")

# csongs \/ = customersongs
def csongs(customerid , musicdata , rentalmatch , divider):
    count , missing , musicdictionary = 0 , [] , {}
    for line in musicdata:
        musicdictionary[line[0].strip()] = line

    for match in rentalmatch:
        customerfound = match[3].strip() == customerid
        notreturned = not match[2].strip()
        if customerfound and notreturned:
            record_id = match[0].strip()
            if record_id in musicdictionary:
                count += 1
                displayresult(divider , count , musicdictionary[record_id])
            else:
                missing.append(record_id)
    return count , missing