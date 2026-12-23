import csv
import sys

import numpy as np
import matplotlib.pyplot as plt


def load_points(path):
	with open(path, 'r') as f:
		return np.array([[float(row[0]), float(row[1])] for row in csv.reader(f)])


def ransac_line_fitting(data, n_iterations=100, threshold=1, min_inliers=10):
	best_count = 0
	best_inliers = None

	for i in range(n_iterations):
		p1, p2 = data[np.random.choice(data.shape[0], 2, replace=False), :]
		d = p2 - p1
		length = np.hypot(d[0], d[1])
		if length == 0:
			continue

		# Perpendicular distance from every point to the line through p1 and p2.
		# The cross product also works for a vertical line.
		distances = np.abs(d[0]*(data[:,1]-p1[1]) - d[1]*(data[:,0]-p1[0])) / length
		inliers = data[distances < threshold]

		if len(inliers) >= min_inliers and len(inliers) > best_count:
			best_count = len(inliers)
			best_inliers = inliers

	if best_inliers is None:
		raise ValueError("No line found: relax threshold or min_inliers")

	# Refit on the inliers so the answer does not depend on two noisy points.
	a, b = np.polyfit(best_inliers[:,0], best_inliers[:,1], 1)
	return (a, b), best_inliers


if __name__ == "__main__":
	data = load_points(sys.argv[1] if len(sys.argv) > 1 else '/home/g02/RANSAC_data.csv')
	model, inliers = ransac_line_fitting(data)
	print("y = %.3f x + %.3f, %d of %d points" % (model[0], model[1], len(inliers), len(data)))

	plt.scatter(data[:,0], data[:,1], label="Data")
	plt.scatter(inliers[:,0], inliers[:,1], label="Inliers")
	x_range = np.linspace(data[:,0].min(), data[:,0].max(), 100)
	plt.plot(x_range, model[0]*x_range + model[1], 'r', label="RANSAC line")
	plt.legend()
	plt.xlabel('X')
	plt.ylabel('Y')
	plt.show()
