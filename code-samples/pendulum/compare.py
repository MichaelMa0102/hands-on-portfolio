import numpy as np
import matplotlib.pyplot as plt

g = 9.81
L = 1
c1 = np.pi/4
c2 = 0
t = np.linspace(0, 100, 10000)

omega = np.sqrt(g/L)
theta1 = c1 * np.cos(omega * t) + c2 * np.sin(omega * t)



N = 100
g = 9.81
L = 1
t, step = np.linspace(0, 100, 10000, retstep=True)

theta2 = np.zeros_like(t)

# initial condition
theta2[0] = np.pi / 4
theta2[1] = theta2[0]

for i in range(2, 10000):
    theta2[i] = (2 - step**2 * g / L) * theta2[i-1] - theta2[i-2]

plt.figure()

plt.plot(t, theta2 - theta1, label="Theta(angle)")


plt.xlabel("Time(s)")
plt.ylabel("Angle(rad)")
plt.title("Pendulum Motion without Air Resistance")
plt.grid(True)
plt.legend()
plt.show()
