# Use an official Node.js image
FROM node:20-alpine

# Set the working directory inside the container
WORKDIR /app

# Copy package.json and package-lock.json first
# This caches our dependencies
COPY package*.json ./

# Install all dependencies
RUN npm install

# Copy the rest of the frontend source code
COPY . .

# Expose the port Vite runs on
EXPOSE 5173

# The command to run the dev server
# The --host flag is CRITICAL to expose the server
# outside the container
CMD ["npm", "run", "dev", "--", "--host"]