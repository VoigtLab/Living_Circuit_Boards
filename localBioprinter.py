## Simulation code for Doosthosseini H. et al. (2025)
## Author: Haorong Chen, Hamid Doosthosseini

from collections import Counter
import csv
import numpy as np
from PIL import Image
import os

def _rownumber_to_rowname(num):
    """Return the row name corresponding to the row number.

    For instance 0-> A, 1->B, 2->C, ... 26->AA, 27->AB, ... etc.
    """
    if num < 26:
        return "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[num]
    else:
        return "".join([_rownumber_to_rowname(int(num / 26) - 1),
                        _rownumber_to_rowname(num % 26)])


def bioprint(image_filename, output_filename, bg_color, pigments_wells,
             resolution=(192, 128), transfer_volume=2.5,
             pigment_well_capacity=75000, transfer_rate=150,
             quantified_image_filename=None, destPlateName='1' ):
    pigments_wells, pigments_colors = zip(*pigments_wells.items())

    # Constants of the problem
    colors = np.vstack([np.array(bg_color),
                        np.array(pigments_colors)]).astype(float)
    resolution_w, resolution_h = resolution
    resolution_ratio = 1.0 * resolution_w / resolution_h

    image = Image.open(image_filename)
    height, width = image.size

    # IF THE PICTURE IS HIGHER THAN WIDE, CHANGE THE ORIENTATION

    if height > width:  # definition of height and width may have been switched
        image = image.rotate(90, expand=1) #
        height, width = width, height

    # RESIZE THE PICTURE TO THE PROVIDED RESOLUTION (KEEP THE ASPECT RATIO)

    image_ratio = 1.0 * width / height
    if (height > resolution_h) or (width > resolution_w):
        if image_ratio > resolution_ratio:
            new_size = (int(resolution_w / image_ratio), resolution_w)
            image = image.resize(new_size)
        else:
            new_size = (resolution_h, int(resolution_h * image_ratio))
            image = image.resize(image, new_size)
    image = np.array(image)
    # print(image.shape)
    # np.savetxt('test.csv', image, delimiter=",")
    image = image[:,:,0:3]
    # print(image.size)


    # QUANTIFY THE ORIGINAL IMAGE WITH THE PROVIDED PIGMENTS COLORS

    image_color_distances = np.dstack([
        ((1.0*image - color.reshape((1, 1, 3)))**2).sum(axis=2)
        for color in colors
    ])
    # now image_color_distances[x,y,i] represents the distance between color
    # i and the color of the image pixel at [x,y].
    image_quantnumbers = image_color_distances.argmin(axis=2)

    # CHECK THAT WE WILL HAVE ENOUGH COLORANT

    max_pixels_per_color = pigment_well_capacity / transfer_volume
    counter = Counter(image_quantnumbers.flatten())
    for color, count in counter.items():
        if (color != 0) and (count > max_pixels_per_color):
            err_message = ("Too much pixels of color #%d. " % (color) +
                           "Counted %d, max authorized %d" % (
                           count, max_pixels_per_color))
            # raise ValueError(err_message)

    image_quantnumbers = np.fliplr(image_quantnumbers.transpose())
    # WRITE THE CSV
    # TO DO: write the wells in an order that miminizes the Echo's travels.
    for iIgnore in range(len(pigments_wells)):
        if pigments_wells[iIgnore] == 'ignore':
            break
    with open(output_filename, 'a', newline='') as csvfile:
        writer = csv.writer(csvfile, delimiter=',', dialect='excel')
        writer.writerow([u'Source Plate',
                         u'Source Well',
                         u'Destination Plate',
                         u'Destination Well',
                         u'Transfer Volume'])
        for i, row in enumerate(image_quantnumbers):  #
            for j, color in enumerate(row):
                if color != 0 and (color-1)!=iIgnore:
                    writer.writerow([
                        'source',
                        pigments_wells[color-1],  # source well
                        destPlateName,
                        _rownumber_to_rowname(i) + str(j+1),  # target "well"
                        transfer_volume
                        ])

    # ESTIMATE THE PRINTING TIME

    total_pixels = sum([count for (color, count) in counter.items()
                        if color > 0])
    print("%d pixels will be printed in appr. %.1f minutes" % (
          total_pixels, total_pixels / transfer_rate))

    # SAVE THE QUANTIFIED VERSION OF THE IMAGE IF A FILENAME IS PROVIDED

    if quantified_image_filename is not None:
        image_quantified = np.array([colors[y] for y in image_quantnumbers])
        pil_image = Image.fromarray(image_quantified.astype('uint8'))
        pil_image.save(quantified_image_filename)



def layerprint(source_loc, image_filename, output_filename, bg_color, pigments_wells,
             resolution=(192, 128), transfer_volume=2.5,
             pigment_well_capacity=75000, transfer_rate=150,
             quantified_image_filename=None, prefix = '_preview_', suffix = '_'):

    pigments_wells, pigments_colors = zip(*pigments_wells.items())

    # Constants of the problem
    colors = np.array(pigments_colors).astype(float)
    resolution_w, resolution_h = resolution
    resolution_ratio = 1.0 * resolution_w / resolution_h

    image = Image.open(image_filename)
    height, width = image.size

    # IF THE PICTURE IS HIGHER THAN WIDE, CHANGE THE ORIENTATION

    if height > width:  # definition of height and width may have been switched
        image = image.rotate(90, expand=1) #
        height, width = width, height

    # RESIZE THE PICTURE TO THE PROVIDED RESOLUTION (KEEP THE ASPECT RATIO)

    image_ratio = 1.0 * width / height
    if (height > resolution_h) or (width > resolution_w):
        if image_ratio > resolution_ratio:
            new_size = (int(resolution_w / image_ratio), resolution_w)
            image = image.resize(new_size)
        else:
            new_size = (resolution_h, int(resolution_h * image_ratio))
            image = image.resize(image, new_size)
    image = np.array(image)
    # print(image.shape)
    # np.savetxt('test.csv', image, delimiter=",")
    image = image[:,:,0:3]
    # print(image.size)

    # QUANTIFY THE ORIGINAL IMAGE WITH THE PROVIDED PIGMENTS COLORS

    image_color_distances = np.dstack([
        ((1.0*image - color.reshape((1, 1, 3)))**2).sum(axis=2)
        for color in colors
    ])
    # now image_color_distances[x,y,i] represents the distance between color
    # i and the color of the image pixel at [x,y].
    image_quantnumbers = image_color_distances.argmin(axis=2)

    # CHECK THAT WE WILL HAVE ENOUGH COLORANT

    # max_pixels_per_color = pigment_well_capacity / transfer_volume
    # counter = Counter(image_quantnumbers.flatten())
    # for color, count in counter.items():
    #     if (color != 0) and (count > max_pixels_per_color):
    #         err_message = ("Too much pixels of color #%d. " % (color) +
    #                        "Counted %d, max authorized %d" % (
    #                        count, max_pixels_per_color))
            # raise ValueError(err_message)
    # print(pigments_wells)
    # print(colors)

    image_quantnumbers = np.fliplr(image_quantnumbers.transpose())
    # WRITE THE CSV
    # TO DO: write the wells in an order that miminizes the Echo's travels.
    # with open(output_filename, 'w', newline='') as csvfile:
    #     writer = csv.writer(csvfile, delimiter=',', dialect='excel')
    #     writer.writerow([u'Source Plate',
    #                      u'Source Well',
    #                      u'Destination Well',
    #                      u'Transfer Volume'])
    #     for i, row in enumerate(image_quantnumbers):  #
    #         for j, color in enumerate(row):
    #             if color != 0:
    #                 writer.writerow([
    #                     'source',
    #                     pigments_wells[color-1],  # source well
    #                     _rownumber_to_rowname(i) + str(j+1),  # target "well"
    #                     transfer_volume])

    # ESTIMATE THE PRINTING TIME

    # total_pixels = sum([count for (color, count) in counter.items()
    #                     if color > 0])
    # print("%d pixels will be printed in appr. %.1f minutes" % (
    #       total_pixels, total_pixels / transfer_rate))

    # SAVE THE QUANTIFIED VERSION OF THE IMAGE IF A FILENAME IS PROVIDED
    palette = Image.open('blank_ref.png')
    palette = np.array(palette)
    color_grey = palette[0,0]
    color_white = palette[1,0]
    # print('colors:')
    # print(color_grey)

    # for iBlank in range(len):
    (m, n) = image_quantnumbers.shape[0:2]
    for i in range(len(pigments_wells)):
        colorName = pigments_wells[i]
        if colorName == 'ignore':
            continue
        scaffold_image_name = prefix + colorName + suffix + '.png'
        scaffold_image_name = os.path.join(source_loc, scaffold_image_name)
        scaffold_image = np.copy(palette)
        # np.full(height, width, [255,255,255])
        # print(scaffold_image[0,0])
        bContainsPixel = 0
        for r in range(m):
            for c in range(n):
                if image_quantnumbers[r,c] == i:
                    scaffold_image[r,c] = color_grey
                    bContainsPixel = 1
        if bContainsPixel == 1:
            pil_image = Image.fromarray(scaffold_image.astype('uint8'))
            pil_image.save(scaffold_image_name)

    np.savetxt("foo.csv", image_quantnumbers, delimiter=",")

    # if quantified_image_filename is not None:
    #     image_quantified = np.array([colors[y] for y in image_quantnumbers])
    #     pil_image = Image.fromarray(image_quantified.astype('uint8'))
    #     pil_image.save(quantified_image_filename)


