#Panagiotis Vlachaitis AM:2121224

#Executed command: pip install yfinance | Pulls data from https://finance.yahoo.com
#The first time the program runs it may, sometimes, take a while to load the information

#Libraries
#---------------------------------------------------------------------------------------------------------------------------------------------#
from tkinter import *
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf
from sklearn.linear_model import LinearRegression
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
#---------------------------------------------------------------------------------------------------------------------------------------------#

#Regression function
def reg(txt):
    #Passing a textbox as arguement
    s = yf.Ticker(txt) #Ticker gets the stock's data from the API
    data = pd.DataFrame(s.history(period='2mo'))    #Creating a pandas dataframe for data of the selected stock | History gets the selected period
    
    #Storing the index of the dataframe as a numerical value to the DayNum field, to use as index for the regression (DatetimeIndex type will not work)
    data['DayNum'] = (data.index - data.index[0]).days #Calculating the Distance of every index with the first, in days so we can have a numerical value
    y = data['Close']
    #Reshaping the array because linear regression requires a 2D array
    x = data['DayNum'].values.reshape(-1,1) 
    X_train,X_test,y_train,y_test = train_test_split(x,y,test_size=0.3,random_state=0)  #Training of the model
    
    model = LinearRegression().fit(X_train, y_train) #Fitting the model
    test = model.predict(X_test)    #Testing the model
    mae = mean_squared_error(y_test, test)  #Evaluating the model using mean squared error
    pr_Day=data['DayNum'].iloc[-1]+2  #Selecting the prediction day |.iloc get the last valid element of the array
    pred1 = model.predict(np.array([[pr_Day]]))      #Predicting the next time instance
    
    return pred1,mae,data,pr_Day  #Returning the variables that will be needed

#---------------------------------------------------------------------------------------------------------------------------------------------#

#Stock plotting function
def stockplt():
     figure.clear()  #Clears the figure frame
     #Ticker calls a specific stock data to use from the API  | tb.get gets the input from the TB text box
     plabel.config(text='')   #Clearing the label so the GUI looks a bit cleaner
     elabel.config(text='')    #      -//-
     s = yf.Ticker(TB.get(1.0,'end-1c')) 
     data = pd.DataFrame(s.history(period='1y'))
     #Ploting the data
     plt.plot(data.index,data['Close'])
     #x,y labels
     plt.xlabel('Date')
     plt.ylabel('Value')
     canvas.draw()   #draws the above in the frame
     
#---------------------------------------------------------------------------------------------------------------------------------------------#
     
#Regression plotting function
def Regplt():
    figure.clear()
    plabel.config(text='')
    elabel.config(text='')
    
    #Calling the regression function for the plotting
    pr,er,data,Day = reg(TB.get(1.0,'end-1c'))
    
    #Plotting
    plt.title('PREDICTION')
    plt.plot(data['DayNum'],data['Close'])
    plt.xlabel('Date')
    plt.ylabel('Value')
    plt.scatter(Day, pr, c = 'purple')
    plt.legend(['Stock last 60 days','prediction'], loc='lower right')
    plabel.config(text=f'Predicted value:{pr}')
    elabel.config(text=f'Error:[{round(er,3)}]')
    canvas.draw()
    
#---------------------------------------------------------------------------------------------------------------------------------------------#    

#Comparison function
def Comp():
   #Same code with regression just for 2 stocks
   figure.clear()
   plabel.config(text='')
   elabel.config(text='')
   
   
   stock1 = TB.get(1.0,'end-1c')
   stock2 = cmptxt.get(1.0,'end-1c')
   
   #Calling the regression function
   pr1,er1,data1,Day1 = reg(stock1)
   pr2,er2,data2,Day2 = reg(stock2)  #Using the arguement of the function we can parse 2 different stocks
   
   #Plotting
   plt.title('COMPARISON')
   plt.plot(data1['DayNum'],data1['Close'], c = 'red')
   plt.plot(data2['DayNum'],data2['Close'], c = 'Blue')
   plt.xlabel('Date')
   plt.ylabel('Value')
   plt.scatter(Day1, pr1, c = 'purple')
   plt.scatter(Day2, pr2, c = 'blue')
   plt.legend([TB.get(1.0,'end-1c') + ' Last 60 days',cmptxt.get(1.0,'end-1c') + ' Last 60 Days','Prediction 1','Prediction 2'], loc='best')
   plabel.config(text=f'Prediction of {stock1}:{pr1}, Prediction of {stock2}:{pr2}')
   elabel.config(text=f'Error of {stock1}:[{round(er1,3)}], Error of {stock2}:[{round(er2,3)}]')
   canvas.draw()

#---------------------------------------------------------------------------------------------------------------------------------------------#

#GUI part

#The main window frame called root
root = Tk()

root.geometry('800x700') #Window size
root.title('THE PREDICTOR')
root.configure(bg='#8fd3fe')

#1st Label
label1 = Label(root,text='Enter Stock Name:',font='Calibri 24 bold',bg = '#8fd3fe')
label1.pack(pady=7)

#Textbox 1
TB = Text(root,width=25,height=1)
TB.pack(pady=7)

#Button to show the graph
Show = Button(root,padx=20,command=stockplt,text='Show me!')
Show.pack(pady=7)

#Frame for the graph
frame = Frame(root,bg='#8fd3fe')

figure,ax = plt.subplots(figsize=(8,4))
plt.xlabel('Date')
plt.ylabel('Value')
canvas = FigureCanvasTkAgg(figure,master = root)
canvas.get_tk_widget().pack()

frame.pack()

#Prediction button
pre = Button(root,padx=20,text='PREDICT!',command=Regplt)
pre.pack(side='left',padx=40)

#Comparison button
cmp = Button(root,padx=20,text='COMPARE!',command=Comp)
cmp.pack(side='right',padx=40,pady=10)

#Global label so that we can show the prediction in text and then, when calling the other functions, either disappears or changes

plabel = Label(root,text='',font='Calibri 11',bg='#8fd3fe')
elabel = Label(root,text='',font='Calibri 11',bg='#8fd3fe')

#Comparison text box
cmptxt = Text(root,width=10,height=1)
plabel.pack(anchor='n')
elabel.pack(anchor='n')
cmptxt.pack(side='right',anchor='n',pady=79)

root.mainloop() #GUI loop

#---------------------------------------------------------------------------------------------------------------------------------------------#