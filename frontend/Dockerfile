FROM node:20-alpine

WORKDIR /app

# Copy package files first for better layer caching
COPY package*.json ./
RUN npm install

# Copy the rest of the application
COPY . .

# Use 0.0.0.0 so the dev server is accessible outside the container
ENV HOST=0.0.0.0
EXPOSE 3000

CMD ["npm", "run", "dev"]
