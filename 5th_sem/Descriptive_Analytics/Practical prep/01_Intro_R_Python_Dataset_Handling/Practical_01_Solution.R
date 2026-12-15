# Practical 1: Introduction to R Programming and Dataset Handling

# Program 1: Basic Arithmetic Operations
cat("--- Program 1: Arithmetic Operations ---\n")
a <- 7
b <- 5

cat("a =", a, "| b =", b, "\n")
cat("Addition (+):", a + b, "\n")
cat("Subtraction (-):", a - b, "\n")
cat("Multiplication (*):", a * b, "\n")
cat("Power (^):", a ^ b, "\n")

if (b != 0) {
  cat("Division (/):", a / b, "\n")
  cat("Floor Division (%/%):", a %/% b, "\n")
  cat("Modulus (%%):", a %% b, "\n")
} else {
  cat("Division, floor division, and modulus by zero are not possible.\n")
}

# Program 2: Create and Explore a Dataset
cat("\n--- Program 2: Data Frame Exploration ---\n")
students <- data.frame(
  Name  = c("Amit", "Rahul", "Priya", "Sneha", "Rohan"),
  Age   = c(20, 21, 19, 20, 22),
  Marks = c(85, 90, 78, 92, 88),
  City  = c("Pune", "Mumbai", "Pune", "Nashik", "Mumbai")
)

print(students)
print(head(students, 3))
str(students)
print(summary(students))
cat("Dimensions:", dim(students), "\n")
print(colSums(is.na(students)))

# Program 3: Load External CSV / Excel Dataset
cat("\n--- Program 3: External Dataset Loading ---\n")
iris_df <- read.csv("../../Labs/iris.csv")
cat("CSV Dimensions:", dim(iris_df), "\n")
print(head(iris_df, 5))
print(summary(iris_df))

# Excel in R:
# library(readxl)
# excel_df <- read_excel("../../BI/Book1.xlsx", range = "C3:H13")
# print(head(excel_df))
