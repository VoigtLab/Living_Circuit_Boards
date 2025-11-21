## Picklist generator code for Doosthosseini H. et al. (2025)
## Author: Haorong Chen, Hamid Doosthosseini

from localBioprinter import bioprint
import os
import shutil
from PIL import Image as ig
import numpy as np
import send2trash
from tkinter import Tk
from tkinter.filedialog import askopenfilename

enumer_wells = {
    "ignore": [128, 128, 128],  #ignore grey
    "1":[0,184,0],
    "3":[8,176,0],
    "5":[16,168,0],
    "7":[24,160,0],
    "9":[32,152,0],
    "11":[40,144,0],
    "13":[48,136,0],
    "15":[56,128,0],
    "17":[64,120,0],
    "19":[72,112,0],
    "21":[80,104,0],
    "23":[88,96,0],
    "2":[96,88,0],
    "4":[104,80,0],
    "6":[112,72,0],
    "8":[120,64,0],
    "10":[128,56,0],
    "12":[136,48,0],
    "14":[144,40,0],
    "16":[152,32,0],
    "18":[160,24,0],
    "20":[168,16,0],
    "22":[176,8,0],
    "24":[184,0,0],
}

manual_wells = {
    "ignore": [128, 128, 128],  #ignore grey
    "background": [255, 255, 255], # white is background
    "1": [255, 0, 0],  # red is col 1
    "3": [170, 128, 0],  # orange/dark yellow is col 3
    "5": [255, 255, 0],  # yellow is col 5
    "7": [0, 255, 0],  # green is col 7
    "9": [0, 255, 255],  # cyan is col 9
    "11": [0, 0, 255],  # blue is col 11
    "13": [255, 0, 255],  # magenta is col 13
    "15": [0, 0, 0],  # black is col 15
    "17": [0,170,128],
    "19": [128,0,170],
    "21": [255,100,0],
    "23": [125,25,25]
}

img_exts = {'.png', '.jpg', '.jpeg', '.tif', '.tiff', '.bmp'}

def mergePreviewPNG(outImageName, destLoc, fileName):
    outPath = os.path.join(destLoc, outImageName)
    addPath = os.path.join(destLoc, fileName)
    if not os.path.exists(outPath):
        shutil.copy(addPath, outPath)
        return()
    else:
        destArray = ig.open(outPath)
        destArray = np.array(destArray)
        addArray = ig.open(addPath)
        addArray = np.array(addArray)
        (m, n) = addArray.shape[0:2]
    for i in range(m):
        for j in range(n):
            if (addArray[i,j] == [255,255,255]).all():  # ignore blank pixel
                continue  
            if (addArray[i,j] == [128,128,128]).all():  # ignore reference pixel
                continue  
            else:  # pixel needs to be added
                if (destArray[i,j] == [255,255,255]).all() or \
                    (destArray[i,j] == [128,128,128]).all():  # dest pixel is empty
                    destArray[i,j] = addArray[i,j]  # write in dest
                else:  # dest pixel is occupied, conflict
                    print('conflict: ' + fileName + ' at [' + str(i) + ', ' + str(j))
    outPNG = ig.fromarray(destArray.astype('uint8'))
    outPNG.save(outPath)


def mergeCSV(f_out, folderName, fileName):
    columnName = fileName.split('_')[2]
    columnName = columnName.split('.')[0]
    f_in = open(os.path.join(folderName, fileName), 'r')
    for line in f_in:
        cells = line.strip().split(',')
        if not cells[0].startswith('Source'):
            f_out.write(cells[0])
            f_out.write(',' + columnName + cells[1])
            f_out.write(',' + cells[2])
            f_out.write(',' + cells[3])
            f_out.write(',' + cells[4])
            f_out.write('\n')
    f_in.close()


def autoprint(picFileName, sourceLoc, destLoc):
    baseName = os.path.splitext(picFileName)[-2]
    
    x = baseName.split('_')
    plateName = x[0]
    baseName = x[1]
    if len(x) > 2:
        tv_name = x[-1]
    else:
        tv_name = 'undefined'
    # print(tv_name,tv_name.endswith('lo'))
    if tv_name.endswith('max'):
        tv = 25
    elif tv_name.endswith('hi'):
        tv=10
    elif tv_name.endswith('mid'):
        tv=5
    elif tv_name.endswith('lo'):
        tv=2.5
    else:
        tv=2.5
    print(tv_name)
    print(tv)
    fEnumerate = 0
    if baseName.startswith('y'):
        fEnumerate = 1  # flag denoting this is a layer of enumerating parts
        baseName = baseName[1:]
    csvFileName= 'zz_' + plateName + '_' + baseName + ".csv"
    previewFileName= "preview_" + plateName + '_' +baseName+".png"
    if fEnumerate != 0:
        bioprint(
            resolution=(211, 151),
            image_filename=os.path.join(sourceLoc, picFileName), # ../docs/_static/images/
            output_filename=os.path.join(sourceLoc, csvFileName),
            transfer_volume=tv,
            # pigment_well_capacity=60000,
            bg_color=[255, 255, 255], # white background represents empty wells
            pigments_wells = enumer_wells,
            quantified_image_filename= previewFileName,
            destPlateName = plateName
        )
    else:
        bioprint(
            resolution=(211, 151),
            image_filename=os.path.join(sourceLoc, picFileName), # ../docs/_static/images/
            output_filename=os.path.join(sourceLoc, csvFileName),
            transfer_volume=tv,
            # pigment_well_capacity=60000,
            bg_color=[255, 255, 255], # white background represents empty wells
            pigments_wells = manual_wells,
            quantified_image_filename= previewFileName,
            destPlateName = plateName
        )
    # shutil.move(picFileName, os.path.join(dest, picFileName)) 
    if destLoc != sourceLoc:
        shutil.move(csvFileName, os.path.join(destLoc, csvFileName))
        shutil.move(previewFileName, os.path.join(destLoc, previewFileName))    

def clean_intermediate_files(sourceLoc, destReloc = None):
    for fileName in os.listdir(sourceLoc):
        # clean up previously generated files
        if fileName.startswith('preview') or fileName.startswith('_preview') or fileName.endswith('.csv'):
            filePath = os.path.join(sourceLoc, fileName)
            print('delete: ' + fileName)
            send2trash.send2trash(filePath)
    print('finished clean up previous files\n')


def main():
    sourceLoc = input('type a folder path: \n')
    destLoc = sourceLoc
    folder_base_name = os.path.basename(sourceLoc)

    clean_intermediate_files(sourceLoc)
    # figure out if need to choose destplateName
    fAddDestPlateName = False
    for fileName in os.listdir(sourceLoc):
        # print(fileName)
        bname, ext = os.path.splitext(fileName)
        if bname.startswith('_') or bname.startswith('preview'):
            continue
        if ext in img_exts:
            if not fileName[0].isnumeric():
                fAddDestPlateName = True
                break
    if fAddDestPlateName == True:
        # addDestPlateName to design png files
        destPlateName = input('type dest plate name')
        for fileName in os.listdir(sourceLoc):
            # print(fileName)
            bname, ext = os.path.splitext(fileName)
            if bname.startswith('_') or bname.startswith('preview'):
                continue
            if ext in img_exts:
                oldPath = os.path.join(sourceLoc, fileName)
                newPath = os.path.join(sourceLoc, destPlateName + '_' + fileName)
                shutil.move(oldPath, newPath)

    # convert image to csv
    for fileName in os.listdir(sourceLoc):
        bname, ext = os.path.splitext(fileName)

        # print(fileName)
        if fileName.startswith('_') or fileName.startswith('preview'):
            continue
        if ext in img_exts:
            if not fileName[0].isnumeric():
                fAddDestPlateName = True
            autoprint(fileName, sourceLoc, destLoc)
        # elif fileName.endswith('.bmp'):

    # combine preview png
    destNames = []
    outImageName = ''
    for fileName in os.listdir(destLoc):
        if fileName.startswith('preview') and fileName.endswith('.png'):
            # a preview image, merge into preview
            destName = fileName.split('_')[1]
            if destName not in destNames:
                outImageName = '_preview_combined_' + destName \
                               + '_' + folder_base_name + '.png'
                destNames.append(destName)
            mergePreviewPNG(outImageName, destLoc, fileName)

    # combine individual csv
    f_out = open(os.path.join(destLoc, '_combined_' + folder_base_name + '.csv'), 'w')
    f_out.write('Source Plate,Source Well,Destination Plate,Destination Well,Transfer Volume\n')
    for fileName in os.listdir(destLoc):
        if fileName.endswith('.csv') and fileName.startswith('zz'):
            mergeCSV(f_out, destLoc, fileName)
    f_out.close()


if __name__ == '__main__':
    main()