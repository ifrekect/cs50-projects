# My Travel Companion

#### Video Demo: https://youtu.be/gaCpmSGK6YM

#### Description:

My Travel Companion is a web-based application built using Python and Flask that allows users to keep track of countries they want to visit and countries they have already visited. The purpose of this project is to provide a simple and personal way to organize travel goals while applying the full set of concepts learned throughout the CS50 course.

The idea for this project came from my personal interest in traveling and exploring different cultures. I wanted to create a project that felt meaningful and practical rather than abstract. This application solves the problem of keeping travel goals organized in one place, instead of scattered across notes, lists, or memory.

The backend of the application is implemented using Flask. The main logic of the application lives in the app.py file, which defines routes for displaying the homepage and adding new countries. Flask handles routing, request processing, and rendering templates. When a user submits information through a form, Flask processes the request and communicates with the database to store or retrieve data.

The database used in this project is SQLite. A database file named travel.db stores all country data. Each entry contains the country name and a visited status. SQLite was chosen because it is lightweight, easy to integrate with Flask, and sufficient for the scale of this project. The database ensures that data persists even when the application is restarted.

HTML templates are used to create the frontend of the application. The layout.html file defines the overall structure of the website, including the page title and navigation links. Other templates such as index.html and add.html extend this layout and populate it with dynamic content. Jinja templating is used to loop through database entries and display each country on the homepage.

The index page displays a list of all countries stored in the database along with their visited status. This page dynamically updates whenever a new country is added. The add country page contains a form that allows users to enter the name of a country and select whether it has already been visited. After submission, the application validates the input, saves the data, and redirects the user back to the homepage.

Basic CSS styling is included to improve readability and layout. While the design is intentionally simple, the styling helps distinguish sections of the page and makes the application easier to navigate. The focus of this project was functionality and clarity rather than advanced visual design.

Throughout the development of this project, I applied key concepts learned in CS50, including Flask routing, form handling, SQL database operations, and template rendering. I also gained a better understanding of how frontend and backend components work together to form a complete web application.

One of the main design decisions was keeping the application minimal. Rather than adding unnecessary complexity, I focused on creating a clean and functional product that clearly demonstrates my understanding of course material. This approach allowed me to fully understand each part of the application instead of relying on advanced features that were outside the scope of the course.

Overall, My Travel Companion represents a complete and functional final project that reflects both my technical progress and my personal interests. This project strengthened my confidence in building web applications and provided a strong foundation for future projects involving Flask and databases.
