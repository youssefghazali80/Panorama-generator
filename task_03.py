from pathlib import Path

import numpy as np
import cv2
import random
import math

np.set_printoptions(suppress=True)


# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

def compute_Homography_RANSAC(good_matches, kp_1, kp_2, image_1, image_2):
    '''
    Docstring for compute_Homography_RANSAC
    
    :param good_matches: parameter to get the best matches indices in both kp_1 and kp_2 
    :param kp_1: Contain the key points for the first Image
    :param kp_2: Contain the key points for the second Image.
    :param image_1: The Image that will be transformed 
    :param image_2: The Image which the other Image will be transformed to.


    '''
    # --- YOUR CODE HERE ---#
    # TODO compute best H transformation using RANSAC algorithm

    # Initialize the best_H to None and max_inliers to zero and decide that we will do 1000 iterations 
    best_H = None
    max_inliers = 0 
    iterations = 1000 
    # PRE-PROCESSING: Extract ALL matched points once (to save time in the loop)
    # Shape should be (N, 1, 2) for perspectiveTransform
    '''
    src_pts = []
    dst_pts = []

    for m in good_matches:
        if isinstance(m, (list, tuple)) and len(m) > 0:
            actual_match = m[0]
        else:
            actual_match = m
            
        src_pts.append(kp_1[actual_match.queryIdx].pt)
        dst_pts.append(kp_2[actual_match.trainIdx].pt)
    '''
    
    all_pts_src = np.float32([kp_1[m[0].queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
    all_pts_dst = np.float32([kp_2[m[0].trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)
    
    '''
    all_pts_src = np.float32(src_pts).reshape(-1, 1, 2)
    all_pts_dst = np.float32(dst_pts).reshape(-1, 1, 2)
    '''
    for i in range (iterations):
        # Pick 4 random points  indices  from the good matches array
        idx = np.random.choice(len(good_matches), size = 4 , replace= False)

        # 2. Get the 4 pairs for DLT
        pts_src_sample = all_pts_src[idx].reshape(4, 2)
        pts_target_sample = all_pts_dst[idx].reshape(4, 2)


        # Initialize the A matrix to fill it in the next step.
        A = []
        # loop on the points and use it to fill Matrix proberly
        for j in range (4):
            x_src = pts_src_sample[j][0]
            y_src = pts_src_sample[j][1]
            x_target = pts_target_sample[j][0]
            y_target = pts_target_sample[j][1]
            # Append the first row of this point
            A.append([ x_src, y_src ,1 , 0, 0, 0,  - x_target * x_src , -x_target * y_src, -x_target  ])

            # Append the second row of this point 
            A.append( [ 0, 0, 0 ,x_src, y_src , 1 , - y_target * x_src, - y_target * y_src,  - y_target  ])

        # Convert the list to numpy array
        A = np.array(A)

        # Compute the SVD of the matrix A
        # S is the left Singular vectors of A, V is the Singular values of A ,D is the Right Singular Vectors of A
        U, S,V_T = np.linalg.svd(A)
        # The solution is the last row of the matrix V_t which is the Singular vector corresponding the smalles singualar value.
        H = V_T[-1,:]

        # Reshape the homography matrix to 3 X 3 Matrix
        H = H.reshape((3,3))
        # Normalize H (Standard practice)
        if H[2, 2] != 0:
            H = H / H[2, 2]


        # We Start using the homgoraphy to all the points to count the number of inliers

        epsilon = 4   # Standard Range to decide if this point an inlier or outlier.
        Transformed_points = cv2.perspectiveTransform(all_pts_src,H)
        error = np.linalg.norm(Transformed_points - all_pts_dst , axis = 2).ravel()
        # count the number of inliers 
        inliers_num = np.sum(error < epsilon)
        
        # Check if this is the best inlier we have 
        if inliers_num > max_inliers:
            max_inliers = inliers_num
            best_H = H








    

    return best_H


def get_best_matches(des_1, des_2, thr=0.3):
    # --- YOUR CODE HERE ---#
    # TODO get best matches
    # Get how many key points are there in each Image.
    num_points_1 = des_1.shape [0]

    good_matches = []
    # loop on the descriptors of every key point in  the first image.
    for kp_1_i in range (num_points_1):


        # loop on the descriptor of every key point in the second image.
        distances  = np.linalg.norm(des_2 - des_1[kp_1_i],axis = 1)
        indices = np.argsort(distances)
        ratio = distances[indices[0]] / (distances[indices[1]]+ 1e-10)
        if ( ratio  <  thr):
            match = cv2.DMatch(kp_1_i, indices[0], distances[indices[0]])
            good_matches.append( [match])


            

        '''
        # Another way to do it using the for loop (slower but easier to understand.)
        for kp_2_i  in range (num_points_2):
            # Compute the euclidian distance 
            temp = des_1[kp_1_i] - des_2[kp_2_i]
            temp = temp ** 2 
            euclidean_distance = np.sqrt (np.sum(temp))
            # Check if this is the best match 
            if euclidean_distance < best_match:
                second_best_match = best_match
                best_match = euclidean_distance
                best_match_index = kp_2_i
            elif euclidean_distance < second_best_match:
                second_best_match = euclidean_distance
        if (best_match / second_best_match <= thr):
            good_matches.append([kp_1_i,best_match_index]) 
        '''    

    # Convert it to numpy array
    return good_matches


def stitch_multiple_images(images, homographies):
    # --- YOUR CODE HERE ---#
    # TODO Stitch multiple images given their homographies
    # Get the width and the height of the reference Image 
    
    height, width ,_ = images[0].shape
    # First Initialize the result Image as black image with 3 times the width to hold all of the photos 
    result = np.zeros (  (height , width *3 , 3),dtype = np.uint8 )
    # Apply translation to all the images becuase most probably the middle image is the reference
    T = np.array(
        [
            [1 , 0, width],
            [0 , 1, 0 ],
            [0,  0, 1]
        ]
    )
    # loop from the last image to the reference 
    for i in range(len(images) - 1, -1, -1):
        wrapped_image = cv2.warpPerspective(images[i], T @ homographies[i],(width *3 ,height),flags = cv2.INTER_LANCZOS4)
        # Get the points where the wrapped_image is not black
        mask = cv2.cvtColor(wrapped_image,cv2.COLOR_BGR2GRAY) > 0 
        result [mask] = wrapped_image[mask]
    return result


def task_03():
    # Load all images
    data_dir = Path(__file__).resolve().parent / "data"
    image_paths = [str(data_dir / f"Fuji_{i}.png") for i in range(1, 4)]
    # --- YOUR CODE HERE ---#
    # TODO read the images and extract key-points

    # Get the number of images 
    num_imgs = len(image_paths)

    # Read the images and store them in  a list
    Images = []
    for i in range (num_imgs):
        image = cv2.imread(image_paths[i])
        if image is None:
            raise FileNotFoundError(f"Could not read image: {image_paths[i]}")
        Images.append(image)

    # Convert The images to gray scale to be able to use SIFT algorithm on it  and store them in a list
    Images_Gray = []
    for i in range (num_imgs):
        Images_Gray.append(cv2.cvtColor(Images[i],cv2.COLOR_BGR2GRAY))

    
    # Initialize A SIFT Object
    sift = cv2.SIFT_create()

    # Detect and Compute on the grayscale versions
    KPs = []
    DESs = []
    # loop on the images and extract the key points and the descriptor of each of them.
    for i in range (num_imgs):
        kp, des = sift.detectAndCompute(Images_Gray[i], None)
        KPs.append(kp)
        DESs.append(des)


    # Visualize those points on the Image.
    '''
    for point in KPs[0]:
        x, y = point.pt
        center = (int(x), int(y))
        cv2.circle(Images[0],center,radius=5 ,color = (0,0,255), thickness=-1)
    cv2.imshow("Key points on Image 1",Images[0])
    cv2.waitKey(0)
    cv2.destroyAllWindows()    
    '''


    # --- YOUR CODE HERE ---#
    # TODO Compute matches between all pairs and visualize them
    # e.g
    # Store the matches for each pair
    Good_matches = {}
    for i in range(num_imgs):
        
        
        for j in range(i + 1, num_imgs):
            print(f"Processing pair {i+1} - {j+1}")
            # Match
            good_matches = get_best_matches(des_1= DESs[i] , des_2= DESs[j])
            Good_matches[(i,j)] = good_matches

            # TODO Visualize matches
            output_img = cv2.drawMatchesKnn(
            Images[i], KPs[i], 
            Images[j], KPs[j], 
            good_matches, 
            outImg=None, 
            matchColor=(0, 255, 0), 
            singlePointColor=(255, 0, 0), 
            matchesMask=None, 
            flags=cv2.DrawMatchesFlags_DEFAULT
            )
            cv2.imshow(f"good matches for pair {i+1} and {j+1}" ,output_img)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
          

    # --- YOUR CODE HERE ---#
    # TODO Find optimal reference image based on the computed matches
    # We will count the number of good matches for each pair and the image that has the highest number 
    #       of matches will be the reference
    # Calculate scores based on the tuple keys (0,1), (0,2), (1,2)

    Image_1_matches = len(Good_matches[(0, 1)]) + len(Good_matches[(0, 2)])
    Image_2_matches = len(Good_matches[(0, 1)]) + len(Good_matches[(1, 2)])
    Image_3_matches = len(Good_matches[(0, 2)]) + len(Good_matches[(1, 2)])
    print (Image_1_matches,Image_2_matches,Image_3_matches)
    # Create
    Reference_Image_index = 0
    Other_Images_indices = []


    # Check which Image will be the reference Image 
    # And append all the other Images in the Other_Images Array.\
    # Replace your long if/else if/else block with this:
    scores = [Image_1_matches, Image_2_matches, Image_3_matches]
    Reference_Image_index = np.argmax(scores)
    Other_Images_indices = [idx for idx in range(num_imgs) if idx != Reference_Image_index]

    print(f"The reference Image chosen is Image {Reference_Image_index + 1}")




    # --- YOUR CODE HERE ---#
    # TODO Compute homographies to reference via RANSAC
    # Create  a list to store the homgoraphies of all the images to the reference in an ordered way as the
    # first image will be the reference we make the first homography is the identity matrix 
    homographies = []
    homographies.append(np.eye(3))
    # This will have 
    for i in Other_Images_indices:
        print(f"Matching Image {i+1} to Reference Image {Reference_Image_index+1}")
    
        # Match directly: Image 'i' is Query, Reference is Train
        current_matches = get_best_matches(DESs[i], DESs[Reference_Image_index], thr=0.3)
    
        # Compute Homography: Maps Image 'i' -> Reference
        H = compute_Homography_RANSAC(current_matches, KPs[i], KPs[Reference_Image_index], Images[i], Images[Reference_Image_index])
    
        homographies.append(H)


    # --- YOUR CODE HERE ---#
    # TODO visualize and save the final panorama
    print("Creating final panorama...")
    # Create a new array to contain the reference image as the first image then we 
    # in order
    images_ordered = []
    images_ordered.append (Images[Reference_Image_index])
    for idx in Other_Images_indices:
        images_ordered.append(Images[idx])
    final_panorama = stitch_multiple_images(images_ordered, homographies)
    cv2.imshow("final Panorama",  final_panorama)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    task_03()