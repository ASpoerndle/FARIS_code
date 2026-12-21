import numpy as np

def skew(w: np.ndarray) -> np.ndarray:
    """Convert a 3D vector into a 3x3 skew-symmetric matrix."""
    return np.array([
        [ 0.0,  -w[2],  w[1]],
        [ w[2],  0.0,  -w[0]],
        [-w[1],  w[0],  0.0 ]
    ])

def make_screw_axis(omega: np.ndarray, q: np.ndarray) -> np.ndarray:
    """Build a 6D revolute screw axis S = [omega, v] from axis direction and a point on the axis."""
    omega = np.asarray(omega, dtype=float)
    omega = omega / np.linalg.norm(omega)  # Ensure unit vector
    q = np.asarray(q, dtype=float)
    v = -np.cross(omega, q)
    return np.concatenate([omega, v])

def matrix_exp6(S: np.ndarray, theta: float) -> np.ndarray:
    """Compute the 4x4 homogeneous transformation matrix e^([S]*theta) using Rodrigues' formula."""
    w = S[:3]
    v = S[3:]
    w_hat = skew(w)
    w_hat2 = w_hat @ w_hat

    # Rotation matrix R = e^([w]*theta)
    R = np.eye(3) + np.sin(theta) * w_hat + (1.0 - np.cos(theta)) * w_hat2

    # Translation matrix G(theta)
    G = (np.eye(3) * theta
         + (1.0 - np.cos(theta)) * w_hat
         + (theta - np.sin(theta)) * w_hat2)

    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = G @ v
    return T

class FiveDOFArmPoE:
    def __init__(self, L1: float, L2: float, L3: float, L5: float):
        """
        Link lengths (in meters or mm):
          L1: Base to shoulder height
          L2: Upper arm (shoulder to elbow)
          L3: Forearm (elbow to wrist pitch)
          L5: Wrist pitch to end-effector tip
        Home configuration (all thetas = 0): arm standing straight up along +Z.
        """
        self.M = np.eye(4)
        self.M[2, 3] = L1 + L2 + L3 + L5

        # Define each joint's rotation axis (omega) and a point on that axis (q) at home
        self.S_list = [
            make_screw_axis([0, 0, 1], [0, 0, 0]),                # Joint 1: Base yaw (around Z)
            make_screw_axis([0, 1, 0], [0, 0, L1]),               # Joint 2: Shoulder pitch (around Y)
            make_screw_axis([0, 1, 0], [0, 0, L1 + L2]),          # Joint 3: Elbow pitch (around Y)
            make_screw_axis([0, 1, 0], [0, 0, L1 + L2 + L3]),     # Joint 4: Wrist pitch (around Y)
            make_screw_axis([0, 0, 1], [0, 0, L1 + L2 + L3]),     # Joint 5: Wrist roll (around Z)
        ]

    def forward_kinematics(self, joint_angles: list[float]) -> np.ndarray:
        """
        Compute the 4x4 end-effector pose T(theta) in the space frame.
        joint_angles: [theta1, theta2, theta3, theta4, theta5] in radians.
        """
        if len(joint_angles) != 5:
            raise ValueError("Expected exactly 5 joint angles.")

        # Space-frame PoE: T = e^([S1]q1) * ... * e^([S5]q5) * M
        T = self.M.copy()
        for S, theta in zip(reversed(self.S_list), reversed(joint_angles)):
            T = matrix_exp6(S, theta) @ T
        return T

# --- Example Usage ---
if __name__ == "__main__":
    # Example dimensions in meters
    arm = FiveDOFArmPoE(L1=0.08, L2=0.312, L3=0.312, L5=0.01)

    # 1. Home configuration (all zeros -> tip should be at [0, 0, 0.80])
    T_home = arm.forward_kinematics([0, 0, 0, 0, 0])
    print("Home Position (x, y, z):", np.round(T_home[:3, 3], 4))

    # 2. Sample pose: 90 deg base yaw, 45 deg shoulder, -45 deg elbow, 0 wrist pitch, 30 deg wrist roll
    q_deg = [0, 90, -0, 0, 0]
    q_rad = np.deg2rad(q_deg)
    T_pose = arm.forward_kinematics(q_rad)

    print("\nTarget Pose Position (x, y, z):", np.round(T_pose[:3, 3], 4))
    print("Target Pose Rotation Matrix:\n", np.round(T_pose[:3, :3], 4))