"""
Created on Thu Jan 11 16:32:04 2024

@author: Panagiotis Vlachaitis
AM:2121224
Mail:pvlachaitis.uth.gr

Core idea of the genetic algorithm's solution:
Every GENE VALUE reprisents the number of a truck
Every GENE INDEX reprisents the number of a pack
So with that in mind, if we assume we have 2 trucks and 3 packs a chromosome (solution) would look like this
[0,1,0]
1st pack goes into the 1st truck 2nd pack goes into the 2nd truck and 3rd pack goes into the 1st truck
When a pack is not inside any of the trucks it has -1 assigned to it
We solve the problem assuming that:
    1)we want to maximize the fullness of each truck as much as we can (meaning that a valid solution [0,0,0] is better than [0,0,1] which is bin packing problem's core)
    2)Each of the packages must be a rectangle/square of some dimension which is greater than 0
    3)Each of the packages cannot overlap with each other
    4)Package sides are placed parallel to the truck's side
Most of the genetic algorithm's code is taken from the lab's while applicating the 2d bin packing problem with rotation of objects
The fitness function is calculated like so:
    let SP be the sum of the total area of each PLACED packet
    let TA be the total area of a SINGLE truck
    let NP be the total number of packs that fit into a single truck
    fitness = sum((SP/TA) * NP)
    So to simplify for each truck, we calculate the total area of the placed packs divided by the total area of the said truck multiplied by the number of packs that fit into this truck
    By doing this we are rewarding the solution that maximizes the fullness of a said truck while respecting the said criteria 
    
    Lastly the way we implement the criteria can be found in the CheckValid function but it will also be summarized here:
        1)We assume that when a package is placed in the bottom left corner of the truck
        2)From that point forward we split the truck like a binary search tree to form the "subtrucks", essentially, cutting the truck in half from the top point of the pack
        3)We have 2 types of subtrucks the right side (To the right of the placed pack) and the upper side (upper side of the placed pack)
        4)Each time a pack is placed in a subtruck it will branch out into 2 (not always as seen in the function) new right/upper trucks
    
Credits:
    It should be noted that the ideas of the binary tree and the mathematical form of the fitness function are not entirelly mine and they can be found in the papers liked bellow:
        Paper about Two-Dimensional Rectangular Packing Problem using Genetic Algorithm: https://www.mdpi.com/2076-3417/11/1/413#
        A guy solving the problem in javascript: https://codeincomplete.com/articles/bin-packing/
"""

#------------------------------------------------------------------------------#

import numpy as np
import random as rd   #Some library calls
import copy

#------------------------------------------------------------------------------#

class Truck:        #truck class to make things simpler
    def __init__(self,weight,width,length,height):      #constructor
        self.weight = weight
        self.width = width
        self.length = length
        self.height = height

#------------------------------------------------------------------------------#

class Pack:     #pack class to make things simpler
    def __init__(self,weight,width,length,height,toll):
        self.weight = weight
        self.width = width
        self.length = length
        self.height = height
        self.toll = toll
        self.rotation = False

#------------------------------------------------------------------------------#

def menu():     #Simple menu
    ans=input("1.Add a New Truck\n2.Add a New Package\n0.Exit Program\n")
    return int(ans)

#------------------------------------------------------------------------------#

def addTruck():     #add a truck to the truck array
    weight=input("Enter Truck Weight:")
    width=input("Enter Truck Width:")
    length=input("Enter Truck Length:")
    height=input("Enter Truck Height:")
    return Truck(float(weight), float(width), float(length), float(height))

#------------------------------------------------------------------------------#

def addPack():      #add a pack to the pack array
    weight=input("Enter Pack Weight:")
    width=input("Enter Pack Width:")
    length=input("Enter Pack Length:")
    height=input("Enter Pack Height:")
    toll=input("Enter Pack toll:")
    return Pack(float(weight),float(width),float(length),float(height),float(toll))

#------------------------------------------------------------------------------#

def newSolution(packnum,trucknum):      #Random solution generator
    solution=[]
    for i in range(packnum):        #for every pack we have,insert that pack into a random truck
        solution.append(rd.randint(-1,trucknum-1))
    return solution

#------------------------------------------------------------------------------#

def CheckValid(trucks,packs,solution):  #Checking the validity of said solution
    #With the help of deepcopy we can make an EXACT copy of trucks list but without actually altering any of its objects
    #This is done in order to prevent updating the original object which would make every other solution different and possibly unusable    
    dummyT = copy.deepcopy(trucks)  
    loc = []
    for i in range(len(dummyT)):
        a = []
        for j in range(len(solution)):
            if (i == solution[j]):
                a.append(j)
        loc.append(a)
    #The above code creates a 2d array where each INDEX refers to each truck, and inside the second array is the Index or number of each package INSIDE the said truck
    #i.e something like [[1,2,6],[3,4,5]] means 1st truck got the packages 1,2,6 and 2nd truck got packs 3,4,5
    for i in range(len(loc)):   #for each Truck
        flag = False
        subR = []
        subU = []
        for j in loc[i]:    #for each package inside the above truck
            #Check if the FIRST pack fits inside the whole truck (With the help of a flag)
            #We start by splitting the truck into 2 other "Subtrucks" where schematically we have the right side and the upper side(subR,subU)
            #We then try to keep creating these subtruck and checking if the packages fit while looping through EVERY package that got inserted INTO EVERY truck
            #When we fit a pack into a subtruck it splits again into 2 subtrucks further increasin the amount of each array respectfully
            #When we fit a pack into a subtruck the previous subtruck gets deleted before the next 2 splits get added 
            #In addition we use various technics like when a package fits exactly in the space of the truck
            #Or when a package fits exactly in the space of the subtruck
            #Or when one dimension of a pack is same with corresponding dimension of the truck we reduce the number of added arrays
            #This is done to prevent extended for loop iterations which would result in a really slow run time for bigger input numbers
            #Moreover we have a dedicated section to check if the package can fit with rotation
            #its worth noting that the subtruck arrays refer to length as the 0 index and width as the 1 index
            #i.e [[3,5],[2,3]] this means that we have 2 sub-spaces with lengths 3 and 2 and width 5 and 3 respectfully
            if dummyT[i].weight >= packs[j].weight:
                if flag == False:
                    if (dummyT[i].length >= packs[j].length) and (dummyT[i].width >= packs[j].width):
                        dummyT[i].weight -= packs[j].weight
                        flag = True
                        if dummyT[i].width == packs[j].width and dummyT[i].length == packs[j].length:
                            dummyT[i].width = 0
                            dummyT[i].length = 0
                        elif dummyT[i].width == packs[j].width:
                            subU.append([dummyT[i].length-packs[j].length,dummyT[i].width])
                        elif dummyT[i].length == packs[j].length:
                            subR.append([packs[j].length,dummyT[i].width-packs[j].width])
                        else:
                            subR.append([packs[j].length,dummyT[i].width-packs[j].width])
                            subU.append([dummyT[i].length-packs[j].length,dummyT[i].width])
                    elif (dummyT[i].length >= packs[j].width) and (dummyT[i].width >= packs[j].length): #rotation check
                        packs[j].rotation = True
                        dummyT[i].weight -= packs[j].weight
                        flag = True
                        if dummyT[i].width == packs[j].length and dummyT[i].length == packs[j].width:
                            dummyT[i].width = 0
                            dummyT[i].length = 0
                        elif dummyT[i].width == packs[j].length:
                            subU.append([dummyT[i].length-packs[j].width,dummyT[i].width])
                        elif dummyT[i].length == packs[j].width:
                            subR.append([packs[j].width,dummyT[i].width-packs[j].length])
                        else:
                            subR.append([packs[j].width,dummyT[i].width-packs[j].length])
                            subU.append([dummyT[i].length-packs[j].width,dummyT[i].width])
                    else:
                        return False
                else:   #after the 1st split we can now start iterating through the subtrucks
                    fit = False
                    for k in range(len(subU)):  #loop through the upper subtrucks and check if the j pack can fit
                        if (subU[k][1] >= packs[j].width and subU[k][0] >= packs[j].length):
                            if (subU[k][1] == packs[j].width and subU[k][0] == packs[j].length):
                                dummyT[i].weight -= packs[j].weight
                                subU.pop(k)
                                fit = True
                                break
                            elif subU[k][1] == packs[j].width:
                                dummyT[i].weight -= packs[j].weight
                                fit = True
                                tmpl = subU[k][0]
                                tmpw = subU[k][1]
                                subU.pop(k)
                                subU.append([tmpl-packs[j].length,tmpw])
                                break
                            elif subU[k][0] == packs[j].length:
                                dummyT[i].weight -= packs[j].weight
                                fit = True
                                tmpw = subU[k][1]
                                subU.pop(k)
                                subR.append([packs[j].length,tmpw-packs[j].width])
                                break
                            else:
                                dummyT[i].weight -= packs[j].weight
                                fit = True
                                tmpl = subU[k][0]
                                tmpw = subU[k][1]
                                subU.pop(k)
                                subU.append([tmpl-packs[j].length,dummyT[i].width])
                                subR.append([packs[j].length,tmpw-packs[j].width])
                                break
                        elif (subU[k][1] >= packs[j].length and subU[k][0] >= packs[j].width):  #rotation check
                            packs[j].rotation = True
                            dummyT[i].weight -= packs[j].weight
                            if (subU[k][1] == packs[j].length and subU[k][0] == packs[j].width):
                                subU.pop(k)
                                fit = True
                                break
                            elif subU[k][1] == packs[j].length:
                                fit = True
                                tmpl = subU[k][0]
                                tmpw = subU[k][1]
                                subU.pop(k)
                                subU.append([tmpl-packs[j].width,tmpw])
                                break
                            elif subU[k][0] == packs[j].width:
                                fit = True
                                tmpw = subU[k][1]
                                subU.pop(k)
                                subR.append([packs[j].width,tmpw-packs[j].length])
                                break
                            else:
                                fit = True
                                tmpl = subU[k][0]
                                tmpw = subU[k][1]
                                subU.pop(k)
                                subU.append([tmpl-packs[j].width,dummyT[i].width])
                                subR.append([packs[j].width,tmpw-packs[j].length])
                                break
                            
                    if fit == False:    #If fit is still false loop through the right subtrucks
                        for k in range(len(subR)):
                            if (subR[k][1] >= packs[j].width and subR[k][0] >= packs[j].length):
                                if subR[k][1] == packs[j].width and subR[k][0] == packs[j].length:
                                    dummyT[i].weight -= packs[j].weight
                                    subR.pop(k)
                                    fit = True
                                    break
                                elif subR[k][1] == packs[j].width:
                                    dummyT[i].weight -= packs[j].weight
                                    fit = True
                                    tmpl = subR[k][0]
                                    tmpw = subR[k][1]
                                    subR.pop(k)
                                    subU.append([tmpl-packs[j].length,tmpw])
                                    break
                                elif subR[k][0] == packs[j].length:
                                    dummyT[i].weight -= packs[j].weight
                                    fit = True
                                    tmpw = subR[k][1]
                                    subR.pop(k)
                                    subR.append([packs[j].length,tmpw-packs[j].width])
                                    break
                                else:
                                    dummyT[i].weight -= packs[j].weight
                                    fit = True
                                    tmpl = subR[k][0]
                                    tmpw = subR[k][1]
                                    subR.pop(k)
                                    subU.append([tmpl-packs[j].length,tmpw])
                                    subR.append([packs[j].length,tmpw-packs[j].width])
                                    break
                            elif (subR[k][1] >= packs[j].length and subR[k][0] >= packs[j].width):  #rotation check
                                packs[j].rotation = True
                                dummyT[i].weight -= packs[j].weight
                                if (subR[k][1] == packs[j].length and subR[k][0] == packs[j].width):
                                    subR.pop(k)
                                    fit = True
                                    break
                                elif subR[k][1] == packs[j].length:
                                    fit = True
                                    tmpl = subU[k][0]
                                    tmpw = subU[k][1]
                                    subR.pop(k)
                                    subU.append([tmpl-packs[j].width,tmpw])
                                    break
                                elif subR[k][0] == packs[j].width:
                                    fit = True
                                    tmpw = subU[k][1]
                                    subR.pop(k)
                                    subR.append([packs[j].width,tmpw-packs[j].length])
                                    break
                                else:
                                    fit = True
                                    tmpl = subU[k][0]
                                    tmpw = subU[k][1]
                                    subR.pop(k)
                                    subU.append([tmpl-packs[j].width,dummyT[i].width])
                                    subR.append([packs[j].width,tmpw-packs[j].length])
                                    break
                    if fit == False:    #if fit variable is still false after all this then the pack cannot fit anywhere
                        return False
            else:
                return False  
    return True

#------------------------------------------------------------------------------#
#A function to initialize the population
def init_pop(pop_size,packs,trucks):
    population = []
    i=0
    while i < pop_size:
        #solutions must have length of packs number of values and assigned (length of trucks)-1 values
        new_solution = newSolution(len(packs),len(trucks))
        population.append(new_solution)
        i+=1
    return population
        
#------------------------------------------------------------------------------#
#The fitness function which evaluates every solution and assigns a number based on the mathematical formula mentioned in the top comments
#If a solution fails a validation check the fitness is bad and the solution will not proceed to another generation
def Fitness(trucks,packs,population):
    fitness = np.empty(population.shape[0],dtype=float)
    for i in range(len(population)):
        S=0
        if CheckValid(trucks, packs,population[i]) == False:
            fitness[i]=-1
        else:
            for j in range(len(trucks)):
                nump = 0 
                SA = 0
                TA = trucks[j].width * trucks[j].length
                for k in range(len(population[i])):
                    if j == population[i][k]:
                        nump+=1
                        SA+=packs[k].width * packs[k].length
                S += (SA/TA) * nump
        fitness[i] = S
    return fitness

#------------------------------------------------------------------------------#
#The selection function selects the fittest solutions
def selection(fitness,num_parents,population):
    fitness=list(fitness)
    parents = np.empty((num_parents, population.shape[1]),dtype=int)
    for i in range(num_parents):
        max_idx = np.where(fitness == np.max(fitness))
        #max_idx first index refers to an array. Second index refers to the exact value of the array which was assigned
        parents[i,:] = population[max_idx[0][0], :]     
        fitness[max_idx[0][0]] = -99
    return parents
        
#------------------------------------------------------------------------------#
#The crossover function uses the selected parents from the selection to create new solutions
def crossover(parents, num_offsprings):
    parents = np.array(parents)
    children = np.empty((num_offsprings, parents.shape[1]), dtype=int)
    crossover_point = int(parents.shape[1] / 2)
    crossover_rate = 0.8    #80% crossover chance
    i = 0
    while i < num_offsprings:
        parent1_index = i % parents.shape[0]        #combine 1st with 2nd, 2nd with 3rd etc...   ith with 1st    
        parent2_index = (i + 1) % parents.shape[0]
        x = rd.random()
        if x > crossover_rate:  #in the case where we do not crossover the solution, use 1st parent and proceed with the iterations
            children[i,:] = parents[parent1_index,:]
            i+=1
            continue
        children[i, 0:crossover_point] = parents[parent1_index, 0:crossover_point]
        children[i, crossover_point:] = parents[parent2_index, crossover_point:]
        i += 1
    return children

#------------------------------------------------------------------------------#
#The mutation function slightly changes the solutions for the sake of discrimination
#We do not want all our solutions to be similar
def mutation(offsprings,trucks,packs):
    mutants = np.empty((offsprings.shape),dtype=int)
    mutation_rate = 0.35    #35% mutation chance
    for i in range(mutants.shape[0]):
        random_value = rd.random()
        mutants[i,:] = offsprings[i,:]
        if random_value > mutation_rate:
            continue
        random_idx = rd.randint(0,offsprings.shape[1]-1)
        rand_int = rd.randint(-1, len(trucks)-1)
        #if by chance the mutation is the same as the original value keep generating until it is not
        while (mutants[i,random_idx] == rand_int):
            rand_int = rd.randint(-1, len(trucks)-1)
        mutants[i,random_idx] = rand_int
    return mutants

#------------------------------------------------------------------------------#

def optimize(trucks,packs,population,popsize,generations):
    optimal_solution = []
    num_parents = int(popsize[0]/2)     #cut pop size in half for parents and the rest will be their children for the new generation
    numchildren = popsize[0] - num_parents
    
    for i in range(generations):
        fitness = Fitness(trucks,packs,population)          #fitness,sekection,crossover,mutation process for every generation
        parents = selection(fitness,num_parents,population)
        children = crossover(parents,numchildren)
        mutants = mutation(children,trucks,packs)
        population[0:parents.shape[0], :] = parents
        population[parents.shape[0]:, :] = mutants
    
    print('Last generation: \n{}\n'.format(population)) 
    bestfit = Fitness(trucks, packs, population)      
    print('Fitness of the last generation: \n{}\n'.format(bestfit))
    max_fitness = np.where(bestfit == np.max(bestfit))
    optimal_solution.append(population[max_fitness[0][0],:])
    return optimal_solution

#------------------------------------------------------------------------------#

Trucks=[]
Packs=[]

while True: #menu loop
    answer=menu()
    if answer==0:
        print("Goodbye!")
        break
    elif answer==1:
        Trucks.append(addTruck())
        print()
    elif answer==2:
        Packs.append(addPack())
        print()
    else:
        print("Please Enter valid number")

generations = 1000
pop_solutions = 12  #12 seems to be a good balance between runtime and quality of final product
pop_size = (pop_solutions, len(Packs))
population = init_pop(pop_solutions, Packs, Trucks)
population = np.array(population)

print(f"Initial population: \n{population}")
print("\n")

optimal = optimize(Trucks, Packs, population, pop_size, generations)
print(f"The optimal solution with maximum fitness is {np.array(optimal)}")
CheckValid(Trucks,Packs,optimal[0])
value = 0 
for i in range(len(optimal[0])):
     if optimal[0][i] == -1:
         print(f"Package with number {i} could not be placed in any truck")
     else:
         if Packs[i].rotation == False:
             print(f"Place Package with number {i} in truck with number: {optimal[0][i]}")
         elif Packs[i].rotation:
             print(f"Rotate Package by 90 degrees with number {i} in truck with number: {optimal[0][i]}")
         value+= Packs[i].toll
print(f"Total income for the day : {value}")














