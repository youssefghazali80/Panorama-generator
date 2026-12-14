import argparse
from pathlib import Path
import cv2
import numpy as np
import math

np.set_printoptions(suppress=True, precision=5)


def click_event(event, x, y, flags, params):
    # --- YOUR CODE HERE ---#
    # TODO extract x, y coordinates from a mouse event (click)
    # Check if the event a point is clicked
    image = params[0]
    list = params[1]
    if event == cv2.EVENT_LBUTTONDOWN:
       list.append([x,y])
       print(f"Appenden x:{x} ,y:{y} to the list")
       cv2.drawMarker(image, (x, y), (0, 255, 0), markerType=cv2.MARKER_CROSS, markerSize=10, thickness=2)
       cv2.imshow("image", image)


def pick_points(image, window_name='image'):
    """
    Generic point picker.
    """
    img = image.copy()
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    
    num_points = 6                      # How many points will we choose to pick from the image.
    pts_xy = []   # Create an array to store those points
    
    cv2.setMouseCallback(window_name, click_event,[img,pts_xy])


    # --- YOUR CODE HERE ---#
    # TODO get the coordinates from a mouse event (click) for n_points and return the results in an array [n_points, 2]
    cv2.imshow(window_name,image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    print("The points which are marked are  ", pts_xy)

    # TODO mark the selected points on the image
    # Already Did it in the pick points in the image.
    return np.array(pts_xy)

def compute_Perspective(pts_src, pts_target):
    # --- YOUR CODE HERE ---#
    # TODO compute Perspective transformation from a set of corresponding points
    # Do not use RANSAC here
    num_points, _ = pts_src.shape
    Xs_src = pts_src[:,0]
    Ys_src = pts_src[:,1]
    Xs_target = pts_target[:,0]
    Ys_target = pts_target[:,1]

    # initialize the A matrix to fill it in the next step.
    A = []
    # loop on the points and use it to fill Matrix proberly
    for i in range (num_points):
        x_src = Xs_src[i]
        y_src = Ys_src[i]
        x_target = Xs_target[i]
        y_target = Ys_target[i]
        # Append the first row of this point
        A.append([ x_src, y_src ,1 , 0, 0, 0,  - x_target * x_src , -x_target * y_src, -x_target  ])

        # Append the second row of this point 
        A.append( [ 0, 0, 0 ,x_src, y_src , 1 , - y_target * x_src, - y_target * y_src,  - y_target  ])

    # Convert the list to numpy array
    A = np.array(A)
    eigen_values , eigen_vectors = np.linalg.eig( A.T @ A)
    # Get the sorted indices of the eigen values to find the smallest eigen value and pick the corresponding eigen vector
    indices  = np.argsort(eigen_values)
    # Extract the eigen vector corresponding the smallest eigen values and this is the homgoraphy matrix
    homography_matrix = eigen_vectors[:,indices[0]]
    # Reshape the 1D vector of the homgoraphy_matrix returned from the eigen vectors to 3 X 3 matrix
    homography_matrix = homography_matrix.reshape(3,3)
    # Normalize it to make H[2,2] = 1 to follow the standards as the scale does not matter 
    homography_matrix = homography_matrix / homography_matrix[2,2]



    return homography_matrix


def compute_error(H, pts_src, pts_dst):
    # --- YOUR CODE HERE ---#
    # TODO Compute the errors between the transferred and measured points and print the alignment errors.

    

    num_points,_ = pts_src.shape

    # We transpose (.T) to get (2, 6) and stack ones to get (3, 6)
    pts_hom = np.vstack([pts_src.T, np.ones(num_points)])

    # Compute the targets pixels using the computed homography_matrix 
    rays = H @ pts_hom

    # Division: (2, 6) / (1, 6) = (2, 6)
    # Then we transpose back to your original (6, 2) format
    Targets_using_H = (rays[:2, :] / rays[2, :]).T
    residuals = Targets_using_H - pts_dst
    per_point_err = np.linalg.norm(residuals, axis=1).mean()

    return residuals, per_point_err







    

def task_02(args):
    # Load images
    imgA = cv2.imread(args.a)
    imgB = cv2.imread(args.b)
    imgC = cv2.imread(args.c)
    for path, image in ((args.a, imgA), (args.b, imgB), (args.c, imgC)):
        if image is None:
            raise FileNotFoundError(f"Could not read image: {path}")


    '''

    # --- YOUR CODE HERE ---#
    # TODO Step 1: pick points correspondences for image pairs AB and BC
    # For the submission actually provide your selected points as hard-coded arrays and comment out the interactive selection.
    

    AB_correspondonces_coordinates_on_A = pick_points(imgA)
    AB_correspondonces_coordinates_on_B = pick_points(imgB)

    '''
    
    AB_correspondonces_coordinates_on_A = np.array([[507, 669], [580, 663], [574, 554], [502, 553], [496, 426], [605, 436]]  )
    AB_correspondonces_coordinates_on_B = np.array([[18, 753], [159, 748], [158, 590], [18, 588], [15, 406], [234, 415]] )
    
    # --- YOUR CODE HERE ---#
    # TODO Step 2:
    #  Compute perspective transformation between A and B, 

    
    homgoraphy_matrix_AB = compute_Perspective(AB_correspondonces_coordinates_on_A,AB_correspondonces_coordinates_on_B)
    print(homgoraphy_matrix_AB)
    # print errors 
    residual_erros , mean = compute_error(homgoraphy_matrix_AB,AB_correspondonces_coordinates_on_A,AB_correspondonces_coordinates_on_B)
    print ("The error of H_AB is:",residual_erros)
    print ("The mean error H_AB is: ",mean)

    # visualize wraped image AB.
    height,  width,_ = imgB.shape


    #  Define Offsets to fix the negative clipping
    # We use the absolute values of your translation column
    offset_x = int (abs(homgoraphy_matrix_AB[0,2]) + 20)
    offset_y = 0
    # 3. Create Translation Matrix T
    T = np.array([[1, 0, offset_x],
              [0, 1, offset_y],
              [0, 0, 1]])
    
    # Combine: M_new = T @ M
    M_new = T @ homgoraphy_matrix_AB
    wrapped_image_AB = cv2.warpPerspective(imgA,M_new,(width +offset_x, height + offset_y),flags=cv2.INTER_LANCZOS4)
    

    # Trying to sharpen the image to reduce the big difference between the wrapped image and image B
    #gaussian_blur = cv2.GaussianBlur(wrapped_image_AB, (0, 0), 3)
    #wrapped_image_AB = cv2.addWeighted(wrapped_image_AB, 1.5, gaussian_blur, -0.5, 0)
    # Create a Canvas for Image B and place it at the offset
    # This aligns B perfectly with where A was mapped
    canvas_B = np.zeros((height + offset_y, width +offset_x, 3), dtype=np.uint8)
    canvas_B[offset_y : offset_y + height, offset_x : offset_x + width] = imgB

    result = wrapped_image_AB.copy()
    # Only overwrite pixels where B is not black
    mask_B = cv2.cvtColor(canvas_B, cv2.COLOR_BGR2GRAY) > 0
    result[mask_B] = canvas_B[mask_B]
    

    # Extract the overlap strips

    # Create masks for image A (True where pixel is not black)
    mask_A = (wrapped_image_AB.sum(axis=2) > 0)

    #  Find the overlap (where both masks are True)
    overlap_mask = mask_A & mask_B

    #  Get all x-coordinates where overlap exists
    overlap_indices = np.where(overlap_mask.any(axis=0))[0]

    
    start_overlap = overlap_indices[0]
    end_overlap = overlap_indices[-1]
    overlap_width = end_overlap - start_overlap
    print(f"Overlap starts at: {start_overlap}, ends at: {end_overlap}")

    strip_A = wrapped_image_AB[:, start_overlap:end_overlap].astype(np.float32)
    strip_B = canvas_B[:, start_overlap:end_overlap].astype(np.float32)
    # Create the linear gradient (0.0 to 1.0)
    alpha_line = np.linspace(0, 1, overlap_width)

    #Build a 3D mask (Height x OverlapWidth x 3 Channels)
    alpha_mask = np.tile(alpha_line, (height, 1))
    alpha_mask = np.repeat(alpha_mask[:, :, np.newaxis], 3, axis=2)
    # Blend the strips
    blended_strip = (strip_A * (1 - alpha_mask)) + (strip_B * alpha_mask)

    # Insert the blended strip back into the final result
    result[:, start_overlap:end_overlap] = blended_strip.astype(np.uint8)
    ## Crop the top result as there is  bar at the top of image B that disturb the shape of the image
    result = result[30:,:]

    cv2.imshow('Panorama AB', result)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    



    
 
  
    
    # --- YOUR CODE HERE ---#
    # TODO Step 3: Compute perspective transformation between B and C.
    # choose the correspondences point on B and C
    '''
    BC_correspondonces_coordinates_on_B = pick_points(imgB)
    BC_correspondonces_coordinates_on_C = pick_points(imgC)
    '''
    
    BC_correspondonces_coordinates_on_B = np.array([[454, 581], [642, 581], [635, 483], [449, 476], [625, 336], [441, 322]])
    BC_correspondonces_coordinates_on_C = np.array([[12, 605], [190, 607], [190, 446], [11, 470], [191, 198], [10, 258]])
    
    # Compute the homography matrix.
    homgoraphy_matrix_BC = compute_Perspective(BC_correspondonces_coordinates_on_B,BC_correspondonces_coordinates_on_C)


    residual_erros , mean = compute_error(homgoraphy_matrix_BC,BC_correspondonces_coordinates_on_B,BC_correspondonces_coordinates_on_C)
    print ("The error of H_BC is:",residual_erros)
    print ("The mean error H_BC is: ",mean)
    print(homgoraphy_matrix_BC)

    offset_x = 500
    T = np.array([[1, 0, offset_x],
              [0, 1, 0],
              [0, 0, 1]])
    
    # Apply the translation to BC
    M_new = T @ homgoraphy_matrix_BC

    height, width, _ = imgC.shape
    
    wrapped_image_BC = cv2.warpPerspective(imgB,M_new,(width + offset_x , height),flags=cv2.INTER_LANCZOS4)
    
    # Show the wrapped image.
    cv2.imshow("Wrapped Image BC",wrapped_image_BC)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    # --- YOUR CODE HERE ---#
    # TODO Step 4: Derive A->C transformation and visualize stitched panorama ABC.
    # Compute the Homogenous H_AC
    homgoraphy_matrix_AC = homgoraphy_matrix_BC @ homgoraphy_matrix_AB
    print (homgoraphy_matrix_AC)

    

    
    # Combine: M_new = T @ M
    # Apply the translation to AC
    M_new = T @ homgoraphy_matrix_AC
    wrapped_image_AC = cv2.warpPerspective(imgA,M_new,(width +offset_x,height),flags = cv2.INTER_LANCZOS4)
    
    cv2.imshow("Wrapped Image AC", wrapped_image_AC)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

    # Initialize the result Image to go.
    Canvas_C = np.zeros((height, width + offset_x,3),dtype = np.uint8)
    

    # Initialize the panorama as a copy of the wrapped image of AC 
    panorama_ABC = wrapped_image_AC.copy()

    # the we put the part of B on it 
    # Find the pixels in the wrapped image in BC where pixels are not black.
    Mask_BC = cv2.cvtColor(wrapped_image_BC,cv2.COLOR_BGR2GRAY) > 0
    panorama_ABC[Mask_BC] = wrapped_image_BC[Mask_BC]

    # Put Image C on the panorama image 
    Canvas_C [:,offset_x:offset_x+width] = imgC

    # Find the pixels in image Canvas_C which are not black.
    Mask_C = cv2.cvtColor(Canvas_C,cv2.COLOR_BGR2GRAY) > 0
    panorama_ABC[Mask_C] = Canvas_C[Mask_C] 



    cv2.imshow("Panorama ABC", panorama_ABC)
    cv2.waitKey(0)
    cv2.destroyAllWindows()








if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--a", type=str, default=str(Path(__file__).resolve().parent / "data" / "A.png"), help="Image A path")
    parser.add_argument("--b", type=str, default=str(Path(__file__).resolve().parent / "data" / "B.png"), help="Image B path")
    parser.add_argument("--c", type=str, default=str(Path(__file__).resolve().parent / "data" / "C.png"), help="Image C path")
    args = parser.parse_args()
    task_02(args)
