# What I learned building Spacewise

1. A virtual environment gives each project its own private set of libraries, and requirements.txt is the recipe to rebuild it. We commit the recipe, not the 500+ MB kitchen.
2. 'git add' puts changes in the cart, git status checks the cart, and git commit checks out a saved snapshot. .gitignore keeps things out of the cart automatically.
3. 'try/except/finally' is how code handles failure: 'try' the risky thing, 'except' catches the failure so the program doesn't crash, and 'finally' runs no matter what. That's where we put the pause so NBA.com never gets hammered.
