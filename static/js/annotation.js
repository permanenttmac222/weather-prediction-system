// Global variables
let annotations = [];
let selectedAnnotationId = null;
let currentBox = null;
let isDrawing = false;
let isDragging = false;
let isResizing = false;
let resizeHandle = null;
let startX = 0;
let startY = 0;
let currentScale = 1;
let nextAnnotationId = 1;
let hasUnsavedChanges = false;

// DOM elements
const container = document.getElementById('annotation-container');
const canvas = document.getElementById('annotation-canvas');
const image = document.getElementById('annotation-image');
const annotationList = document.getElementById('annotation-list');
const labelList = document.getElementById('label-list');
const saveButton = document.getElementById('save-annotations-btn');
const clearButton = document.getElementById('clear-annotations-btn');
const deleteButton = document.getElementById('delete-selected-btn');
const zoomInButton = document.getElementById('zoom-in-btn');
const zoomOutButton = document.getElementById('zoom-out-btn');
const resetZoomButton = document.getElementById('reset-zoom-btn');
const cursorPosition = document.getElementById('cursor-position');
const imageDimensions = document.getElementById('image-dimensions');
const noAnnotationsMessage = document.getElementById('no-annotations-message');

// Label selection modal
const labelModal = new bootstrap.Modal(document.getElementById('labelSelectionModal'));

// Initialization
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing annotation functionality');
    
    // Check if required DOM elements exist
    if (!container || !canvas || !image) {
        console.error('Required DOM elements not found:', {
            container: !!container,
            canvas: !!canvas,
            image: !!image
        });
        return;
    }
    
    // Bind mouse events
    canvas.addEventListener('mousedown', handleMouseDown);
    canvas.addEventListener('mousemove', handleMouseMove);
    canvas.addEventListener('mouseup', handleMouseUp);
    container.addEventListener('mouseleave', handleMouseLeave);
    
    // Bind keyboard events
    document.addEventListener('keydown', handleKeyDown);
    
    // Load existing annotations
    if (window.existingAnnotations && window.existingAnnotations.length > 0) {
        console.log('Loading existing annotations:', window.existingAnnotations);
        annotations = window.existingAnnotations.map(a => {
            a.id = nextAnnotationId++;
            return a;
        });
        
        // Create annotation boxes and list items
        annotations.forEach(annotation => {
            createAnnotationBox(annotation);
            createAnnotationListItem(annotation);
        });
        
        // Update label counts
        updateLabelCounts();
        
        // Update total annotations count
        if (document.getElementById('total-annotations-count')) {
            document.getElementById('total-annotations-count').textContent = annotations.length;
        }
        
        // Update annotation status
        const annotationStatus = document.getElementById('annotation-status');
        if (annotationStatus) {
            annotationStatus.className = 'badge bg-success';
            annotationStatus.textContent = 'Saved';
        }
        
        // No unsaved changes initially
        hasUnsavedChanges = false;
    } else {
        console.log('No existing annotations');
    }
    
    // Display image dimensions
    image.onload = function() {
        if (imageDimensions) {
            imageDimensions.textContent = `${image.naturalWidth} × ${image.naturalHeight}`;
        }
        console.log('Image loaded:', image.naturalWidth, image.naturalHeight);
    };
    
    // Show coordinates when mouse moves
    if (container && cursorPosition) {
        container.addEventListener('mousemove', function(e) {
            const rect = container.getBoundingClientRect();
            const x = Math.round((e.clientX - rect.left) / currentScale);
            const y = Math.round((e.clientY - rect.top) / currentScale);
            cursorPosition.textContent = `Coordinates: ${x}, ${y}`;
        });
    }
    
    // Bind button events
    if (zoomInButton) zoomInButton.addEventListener('click', zoomIn);
    if (zoomOutButton) zoomOutButton.addEventListener('click', zoomOut);
    if (resetZoomButton) resetZoomButton.addEventListener('click', resetZoom);
    if (clearButton) clearButton.addEventListener('click', clearAnnotations);
    if (saveButton) saveButton.addEventListener('click', saveAnnotations);
    if (deleteButton) deleteButton.addEventListener('click', deleteSelectedAnnotation);
    
    // Bind label selection events
    if (labelList) {
        const labelItems = labelList.querySelectorAll('.label-item');
        labelItems.forEach(item => {
            item.addEventListener('click', function() {
                const labelId = this.dataset.labelId;
                const labelName = this.dataset.labelName;
                const labelColor = this.dataset.labelColor;
                
                if (selectedAnnotationId !== null) {
                    // Update label for selected annotation
                    const annotation = annotations.find(a => a.id === selectedAnnotationId);
                    if (annotation) {
                        annotation.label_id = labelId;
                        annotation.label_name = labelName;
                        annotation.label_color = labelColor;
                        
                        // Update annotation box and list item
                        updateAnnotationBox(annotation);
                        createAnnotationListItem(annotation);
                        
                        // Update label counts
                        updateLabelCounts();
                    }
                }
            });
        });
    }
    
    // Bind label selection events in modal
    const modalLabelItems = document.querySelectorAll('#labelSelectionModal .label-item');
    modalLabelItems.forEach(item => {
        item.addEventListener('click', function() {
            const labelId = this.dataset.labelId;
            const labelName = this.dataset.labelName;
            const labelColor = this.dataset.labelColor;
            
            // Set label for temporary annotation
            if (currentAnnotation) {
                currentAnnotation.label_id = labelId;
                currentAnnotation.label_name = labelName;
                currentAnnotation.label_color = labelColor;
                
                // Add to annotations list
                annotations.push(currentAnnotation);
                
                // Create annotation box and list item
                createAnnotationBox(currentAnnotation);
                createAnnotationListItem(currentAnnotation);
                
                // Update label counts
                updateLabelCounts();
                
                // Update total annotations count
                if (document.getElementById('total-annotations-count')) {
                    document.getElementById('total-annotations-count').textContent = annotations.length;
                }
                
                // Update annotation status to "Unsaved"
                const annotationStatus = document.getElementById('annotation-status');
                if (annotationStatus) {
                    annotationStatus.className = 'badge bg-warning';
                    annotationStatus.textContent = 'Unsaved';
                }
                
                // Mark as having unsaved changes
                hasUnsavedChanges = true;
                
                // Reset temporary annotation
                currentAnnotation = null;
            }
            
            // Close modal
            labelModal.hide();
        });
    });
    
    // Add beforeunload warning
    window.addEventListener('beforeunload', function(e) {
        if (hasUnsavedChanges) {
            const message = 'You have unsaved annotations. Are you sure you want to leave?';
            e.returnValue = message;
            return message;
        }
    });
    
    console.log('Annotation functionality initialized');
});

// Mouse down event handler
function handleMouseDown(e) {
    // Get mouse coordinates relative to container
    const rect = container.getBoundingClientRect();
    startX = (e.clientX - rect.left) / currentScale;
    startY = (e.clientY - rect.top) / currentScale;
    
    // Check if clicked on existing annotation box
    const boxes = canvas.querySelectorAll('.annotation-box');
    let clickedBox = null;
    
    boxes.forEach(box => {
        const boxRect = box.getBoundingClientRect();
        if (e.clientX >= boxRect.left && e.clientX <= boxRect.right &&
            e.clientY >= boxRect.top && e.clientY <= boxRect.bottom) {
            clickedBox = box;
        }
    });
    
    if (clickedBox) {
        // Clicked on existing box
        const id = parseInt(clickedBox.id.replace('box-', ''));
        
        // Check if clicked on resize handle
        const handles = clickedBox.querySelectorAll('.resize-handle');
        let clickedHandle = null;
        
        handles.forEach(handle => {
            const handleRect = handle.getBoundingClientRect();
            if (e.clientX >= handleRect.left && e.clientX <= handleRect.right &&
                e.clientY >= handleRect.top && e.clientY <= handleRect.bottom) {
                clickedHandle = handle;
            }
        });
        
        if (clickedHandle) {
            // Start resizing
            isResizing = true;
            resizeHandle = clickedHandle.className.split(' ')[1]; // Get direction (nw, ne, sw, se)
            selectAnnotation(id);
        } else {
            // Start dragging
            isDragging = true;
            selectAnnotation(id);
        }
    } else {
        // Start drawing new box
        isDrawing = true;
        
        // Deselect current annotation if any
        if (selectedAnnotationId !== null) {
            deselectAnnotation();
        }
        
        // Create new box element
        currentBox = document.createElement('div');
        currentBox.className = 'annotation-box drawing';
        currentBox.style.left = startX + 'px';
        currentBox.style.top = startY + 'px';
        canvas.appendChild(currentBox);
    }
}

// Mouse move event handler
function handleMouseMove(e) {
    // Get mouse coordinates relative to container
    const rect = container.getBoundingClientRect();
    const x = (e.clientX - rect.left) / currentScale;
    const y = (e.clientY - rect.top) / currentScale;
    
    if (isDrawing && currentBox) {
        // Calculate width and height
        const width = Math.abs(x - startX);
        const height = Math.abs(y - startY);
        
        // Calculate top-left coordinates
        const left = Math.min(x, startX);
        const top = Math.min(y, startY);
        
        // Update box position and size
        currentBox.style.left = left + 'px';
        currentBox.style.top = top + 'px';
        currentBox.style.width = width + 'px';
        currentBox.style.height = height + 'px';
    } else if (isDragging && selectedAnnotationId !== null) {
        // Drag selected box
        const annotation = annotations.find(a => a.id === selectedAnnotationId);
        if (annotation) {
            // Calculate offset
            const dx = x - startX;
            const dy = y - startY;
            
            // Update coordinates
            annotation.x += dx;
            annotation.y += dy;
            
            // Ensure within image bounds
            annotation.x = Math.max(0, Math.min(annotation.x, image.naturalWidth - annotation.width));
            annotation.y = Math.max(0, Math.min(annotation.y, image.naturalHeight - annotation.height));
            
            // Update box position
            updateAnnotationBox(annotation);
            
            // Update start coordinates
            startX = x;
            startY = y;
            
            // Update annotation status to "Unsaved"
            const annotationStatus = document.getElementById('annotation-status');
            if (annotationStatus) {
                annotationStatus.className = 'badge bg-warning';
                annotationStatus.textContent = 'Unsaved';
            }
            
            // Mark as having unsaved changes
            hasUnsavedChanges = true;
        }
    } else if (isResizing && selectedAnnotationId !== null) {
        // Resize selected box
        const annotation = annotations.find(a => a.id === selectedAnnotationId);
        if (annotation) {
            // Calculate new position and size based on resize handle
            switch (resizeHandle) {
                case 'nw': // Top-left
                    annotation.width += annotation.x - x;
                    annotation.height += annotation.y - y;
                    annotation.x = x;
                    annotation.y = y;
                    break;
                case 'ne': // Top-right
                    annotation.width = x - annotation.x;
                    annotation.height += annotation.y - y;
                    annotation.y = y;
                    break;
                case 'sw': // Bottom-left
                    annotation.width += annotation.x - x;
                    annotation.height = y - annotation.y;
                    annotation.x = x;
                    break;
                case 'se': // Bottom-right
                    annotation.width = x - annotation.x;
                    annotation.height = y - annotation.y;
                    break;
            }
            
            // Ensure positive width and height
            if (annotation.width < 0) {
                annotation.x += annotation.width;
                annotation.width = Math.abs(annotation.width);
                
                // Switch horizontal handle
                if (resizeHandle === 'nw') resizeHandle = 'ne';
                else if (resizeHandle === 'ne') resizeHandle = 'nw';
                else if (resizeHandle === 'sw') resizeHandle = 'se';
                else if (resizeHandle === 'se') resizeHandle = 'sw';
            }
            
            if (annotation.height < 0) {
                annotation.y += annotation.height;
                annotation.height = Math.abs(annotation.height);
                
                // Switch vertical handle
                if (resizeHandle === 'nw') resizeHandle = 'sw';
                else if (resizeHandle === 'ne') resizeHandle = 'se';
                else if (resizeHandle === 'sw') resizeHandle = 'nw';
                else if (resizeHandle === 'se') resizeHandle = 'ne';
            }
            
            // Ensure within image bounds
            annotation.x = Math.max(0, Math.min(annotation.x, image.naturalWidth - annotation.width));
            annotation.y = Math.max(0, Math.min(annotation.y, image.naturalHeight - annotation.height));
            
            // Update box position and size
            updateAnnotationBox(annotation);
            
            // Update coordinate info in list item
            const item = document.getElementById(`annotation-item-${annotation.id}`);
            if (item) {
                const coordInfo = item.querySelector('small');
                if (coordInfo) {
                    coordInfo.textContent = `(${Math.round(annotation.x)}, ${Math.round(annotation.y)}, ${Math.round(annotation.width)}, ${Math.round(annotation.height)})`;
                }
            }
            
            // Update annotation status to "Unsaved"
            const annotationStatus = document.getElementById('annotation-status');
            if (annotationStatus) {
                annotationStatus.className = 'badge bg-warning';
                annotationStatus.textContent = 'Unsaved';
            }
            
            // Mark as having unsaved changes
            hasUnsavedChanges = true;
        }
    }
}

// Mouse up event handler
function handleMouseUp(e) {
    if (isDrawing && currentBox) {
        // Get box position and size
        const rect = currentBox.getBoundingClientRect();
        const containerRect = container.getBoundingClientRect();
        
        // Calculate coordinates relative to container
        const x = (rect.left - containerRect.left) / currentScale;
        const y = (rect.top - containerRect.top) / currentScale;
        const width = rect.width / currentScale;
        const height = rect.height / currentScale;
        
        // Ignore if box is too small
        if (width < 5 || height < 5) {
            canvas.removeChild(currentBox);
            currentBox = null;
            isDrawing = false;
            return;
        }
        
        // Remove temporary drawing class
        currentBox.classList.remove('drawing');
        
        // Create new annotation object
        const annotation = {
            id: nextAnnotationId++,
            x: x,
            y: y,
            width: width,
            height: height
        };
        
        // Save temporary annotation
        currentAnnotation = annotation;
        
        // Show label selection modal
        showLabelSelectionModal(annotation);
    }
    
    // Reset states
    isDrawing = false;
    isDragging = false;
    isResizing = false;
    resizeHandle = null;
}

// Mouse leave container handler
function handleMouseLeave(e) {
    // Cancel drawing if in progress
    if (isDrawing && currentBox) {
        canvas.removeChild(currentBox);
        currentBox = null;
        isDrawing = false;
    }
    
    // Reset states
    isDragging = false;
    isResizing = false;
    resizeHandle = null;
}

// Create annotation box
function createAnnotationBox(annotation) {
    // Remove existing box
    const existingBox = document.getElementById(`box-${annotation.id}`);
    if (existingBox) {
        canvas.removeChild(existingBox);
    }
    
    // Create new box
    const box = document.createElement('div');
    box.className = 'annotation-box';
    box.id = `box-${annotation.id}`;
    box.style.left = annotation.x + 'px';
    box.style.top = annotation.y + 'px';
    box.style.width = annotation.width + 'px';
    box.style.height = annotation.height + 'px';
    box.style.borderColor = annotation.label_color || '#FF0000';
    
    // Add label
    if (annotation.label_name) {
        const label = document.createElement('div');
        label.className = 'annotation-label';
        label.textContent = annotation.label_name;
        label.style.backgroundColor = annotation.label_color;
        box.appendChild(label);
    }
    
    // Add resize handles
    const handles = ['nw', 'ne', 'sw', 'se'];
    handles.forEach(position => {
        const handle = document.createElement('div');
        handle.className = `resize-handle ${position}`;
        box.appendChild(handle);
    });
    
    // Click to select
    box.addEventListener('mousedown', function(e) {
        // Prevent event bubbling to avoid canvas mousedown
        e.stopPropagation();
        
        // Check if clicked on resize handle
        const handles = box.querySelectorAll('.resize-handle');
        let clickedHandle = null;
        
        handles.forEach(handle => {
            const handleRect = handle.getBoundingClientRect();
            if (e.clientX >= handleRect.left && e.clientX <= handleRect.right &&
                e.clientY >= handleRect.top && e.clientY <= handleRect.bottom) {
                clickedHandle = handle;
            }
        });
        
        if (clickedHandle) {
            // Start resizing
            isResizing = true;
            resizeHandle = clickedHandle.className.split(' ')[1]; // Get direction (nw, ne, sw, se)
            selectAnnotation(annotation.id);
        } else {
            // Start dragging
            isDragging = true;
            selectAnnotation(annotation.id);
        }
        
        // Get mouse coordinates relative to container
        const rect = container.getBoundingClientRect();
        startX = (e.clientX - rect.left) / currentScale;
        startY = (e.clientY - rect.top) / currentScale;
    });
    
    // Add to canvas
    canvas.appendChild(box);
    
    // Mark as having unsaved changes
    hasUnsavedChanges = true;
    
    return box;
}

// Select annotation
function selectAnnotation(id) {
    // Do nothing if already selected
    if (selectedAnnotationId === id) {
        return;
    }
    
    // Deselect previous annotation
    if (selectedAnnotationId !== null) {
        const prevBox = document.getElementById(`box-${selectedAnnotationId}`);
        if (prevBox) {
            prevBox.classList.remove('selected');
        }
        
        const prevItem = document.getElementById(`annotation-item-${selectedAnnotationId}`);
        if (prevItem) {
            prevItem.classList.remove('active');
        }
    }
    
    // Select new annotation
    selectedAnnotationId = id;
    
    // Highlight box
    const box = document.getElementById(`box-${id}`);
    if (box) {
        box.classList.add('selected');
    }
    
    // Highlight list item
    const item = document.getElementById(`annotation-item-${id}`);
    if (item) {
        item.classList.add('active');
        
        // Scroll into view
        item.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
    
    // Enable delete button
    if (deleteButton) {
        deleteButton.disabled = false;
    }
}

// Deselect annotation
function deselectAnnotation() {
    if (selectedAnnotationId === null) {
        return;
    }
    
    // Remove highlight
    const box = document.getElementById(`box-${selectedAnnotationId}`);
    if (box) {
        box.classList.remove('selected');
    }
    
    const item = document.getElementById(`annotation-item-${selectedAnnotationId}`);
    if (item) {
        item.classList.remove('active');
    }
    
    // Reset selected state
    selectedAnnotationId = null;
    
    // Disable delete button
    if (deleteButton) {
        deleteButton.disabled = true;
    }
}

// Delete selected annotation
function deleteSelectedAnnotation() {
    if (selectedAnnotationId === null) {
        console.log('No annotation selected');
        return;
    }
    
    console.log('Deleting annotation:', selectedAnnotationId);
    
    // Delete annotation box
    const box = document.getElementById(`box-${selectedAnnotationId}`);
    if (box) {
        canvas.removeChild(box);
    }
    
    // Delete list item
    const item = document.getElementById(`annotation-item-${selectedAnnotationId}`);
    if (item) {
        annotationList.removeChild(item);
    }
    
    // Remove from array
    const index = annotations.findIndex(a => a.id === selectedAnnotationId);
    if (index !== -1) {
        annotations.splice(index, 1);
    }
    
    // Reset selected state
    selectedAnnotationId = null;
    
    // Disable delete button
    if (deleteButton) {
        deleteButton.disabled = true;
    }
    
    // Update label counts
    updateLabelCounts();
    
    // Update total annotations count
    if (document.getElementById('total-annotations-count')) {
        document.getElementById('total-annotations-count').textContent = annotations.length;
    }
    
    // Show no annotations message if none left
    if (annotations.length === 0 && noAnnotationsMessage) {
        noAnnotationsMessage.style.display = 'block';
    }
    
    // Update annotation status to "Unsaved"
    const annotationStatus = document.getElementById('annotation-status');
    if (annotationStatus) {
        annotationStatus.className = 'badge bg-warning';
        annotationStatus.textContent = 'Unsaved';
    }
    
    // Mark as having unsaved changes
    hasUnsavedChanges = true;
}

// Clear all annotations
function clearAnnotations() {
    if (confirm('Are you sure you want to clear all annotations? This action cannot be undone.')) {
        // Clear canvas
        while (canvas.firstChild) {
            canvas.removeChild(canvas.firstChild);
        }
        
        // Clear list
        while (annotationList.firstChild) {
            annotationList.removeChild(annotationList.firstChild);
        }
        
        // Clear array
        annotations = [];
        
        // Reset selected state
        selectedAnnotationId = null;
        
        // Disable delete button
        if (deleteButton) {
            deleteButton.disabled = true;
        }
        
        // Show "no annotations" message
        if (noAnnotationsMessage) {
            noAnnotationsMessage.style.display = 'block';
        }
        
        // Reset label counts
        updateLabelCounts();
        
        // Mark as having unsaved changes
        hasUnsavedChanges = true;
    }
}

// Update label counts
function updateLabelCounts() {
    // Reset all counts
    document.querySelectorAll('.label-count').forEach(count => {
        count.textContent = '0';
    });
    
    // Count each label's usage
    annotations.forEach(annotation => {
        if (annotation.label_id) {
            const countElement = document.querySelector(`.label-count[data-label-id="${annotation.label_id}"]`);
            if (countElement) {
                const currentCount = parseInt(countElement.textContent);
                countElement.textContent = currentCount + 1;
            }
        }
    });
    
    // Update total annotations count
    const totalCount = document.getElementById('total-annotations-count');
    if (totalCount) {
        totalCount.textContent = annotations.length;
    }
}

// Zoom functions
function zoomIn() {
    currentScale = Math.min(currentScale * 1.2, 5);
    applyZoom();
}

function zoomOut() {
    currentScale = Math.max(currentScale / 1.2, 0.2);
    applyZoom();
}

function resetZoom() {
    currentScale = 1;
    applyZoom();
}

function applyZoom() {
    image.style.transform = `scale(${currentScale})`;
    canvas.style.transform = `scale(${currentScale})`;
    
    // Update all annotation boxes' position and size
    annotations.forEach(updateAnnotationBox);
}

// Show label selection modal when drawing is complete
function showLabelSelectionModal(annotation) {
    // Show modal
    labelModal.show();
    
    // Set click events
    document.querySelectorAll('#labelSelectionModal .label-item').forEach(item => {
        item.onclick = function() {
            // Get label information
            const labelId = parseInt(this.dataset.labelId);
            const labelName = this.dataset.labelName;
            const labelColor = this.dataset.labelColor;
            
            // Update annotation data
            annotation.label_id = labelId;
            annotation.label_name = labelName;
            annotation.label_color = labelColor;
            
            // Update annotation box
            updateAnnotationBox(annotation);
            
            // Update annotation list item
            createAnnotationListItem(annotation);
            
            // Update label counts
            updateLabelCounts();
            
            // Close modal
            labelModal.hide();
        };
    });
}

// Save annotations
function saveAnnotations() {
    console.log('Starting to save annotations...');
    
    // Prepare data to send
    const data = {
        annotations: annotations.map(a => ({
            label_id: a.label_id,
            x: Math.round(a.x),
            y: Math.round(a.y),
            width: Math.round(a.width),
            height: Math.round(a.height)
        }))
    };
    
    console.log('Annotation data:', data);
    console.log('Image ID:', imageId);
    console.log('Save URL:', saveUrl);
    
    // Update total annotations count
    document.getElementById('total-annotations-count').textContent = annotations.length;
    
    // Show saving status
    saveButton.disabled = true;
    saveButton.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Saving...';
    
    // Update annotation status to "Saving"
    const annotationStatus = document.getElementById('annotation-status');
    if (annotationStatus) {
        annotationStatus.className = 'badge bg-info';
        annotationStatus.textContent = 'Saving...';
    }
    
    // Send to server
    fetch(saveUrl, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify(data)
    })
    .then(response => {
        console.log('Server response status:', response.status);
        return response.json();
    })
    .then(data => {
        console.log('Server response data:', data);
        
        if (data.status === 'success') {
            // Save successful, update status to "Saved"
            if (annotationStatus) {
                annotationStatus.className = 'badge bg-success';
                annotationStatus.textContent = 'Saved';
            }
            
            // Update annotation status in task list (if on the same page)
            if (typeof imageId !== 'undefined') {
                const taskListItem = document.querySelector(`tr[data-image-id="${imageId}"] .badge`);
                console.log('Looking for annotation status element:', `tr[data-image-id="${imageId}"] .badge`, taskListItem);
                
                if (taskListItem) {
                    taskListItem.className = 'badge bg-success';
                    taskListItem.textContent = 'Annotated';
                }
            }
            
            // Mark as saved to prevent warning when leaving page
            hasUnsavedChanges = false;
            
            // Auto navigate to next image if available
            const nextButton = document.querySelector('a.btn-outline-primary[href*="annotate_image"]:not([disabled])');
            if (nextButton && autoNext) {
                console.log('Auto navigating to next image');
                nextButton.click();
            }
        } else {
            // Save failed, update status to "Save Failed"
            if (annotationStatus) {
                annotationStatus.className = 'badge bg-danger';
                annotationStatus.textContent = 'Save Failed';
            }
            
            // Show error message
            console.error('Save failed:', data.message);
            alert('Save failed: ' + data.message);
        }
    })
    .catch(error => {
        console.error('Error saving annotations:', error);
        
        // Error occurred, update status to "Save Failed"
        if (annotationStatus) {
            annotationStatus.className = 'badge bg-danger';
            annotationStatus.textContent = 'Save Failed';
        }
        
        alert('Error saving annotations: ' + error.message);
    })
    .finally(() => {
        // Restore button state
        saveButton.disabled = false;
        saveButton.innerHTML = '<i class="bi bi-save"></i> Save Annotations';
        console.log('Save operation completed');
    });
}

// Update annotation box
function updateAnnotationBox(annotation) {
    const box = document.getElementById(`box-${annotation.id}`);
    if (!box) return;
    
    // Update position and size
    box.style.left = annotation.x + 'px';
    box.style.top = annotation.y + 'px';
    box.style.width = annotation.width + 'px';
    box.style.height = annotation.height + 'px';
    
    // Update border color
    box.style.borderColor = annotation.label_color || '#FF0000';
    
    // Update or add label
    let label = box.querySelector('.annotation-label');
    if (annotation.label_name) {
        if (!label) {
            label = document.createElement('div');
            label.className = 'annotation-label';
            box.appendChild(label);
        }
        label.textContent = annotation.label_name;
        label.style.backgroundColor = annotation.label_color;
    } else if (label) {
        box.removeChild(label);
    }
    
    // Ensure resize handles exist
    const handles = ['nw', 'ne', 'sw', 'se'];
    handles.forEach(position => {
        let handle = box.querySelector(`.resize-handle.${position}`);
        if (!handle) {
            handle = document.createElement('div');
            handle.className = `resize-handle ${position}`;
            box.appendChild(handle);
        }
    });
    
    // Mark as having unsaved changes
    hasUnsavedChanges = true;
}

// Create annotation list item
function createAnnotationListItem(annotation) {
    // Remove existing list item
    const existingItem = document.getElementById(`annotation-item-${annotation.id}`);
    if (existingItem) {
        existingItem.remove();
    }
    
    // Create new list item
    const item = document.createElement('div');
    item.className = 'list-group-item d-flex justify-content-between align-items-center';
    item.id = `annotation-item-${annotation.id}`;
    
    // Label information
    const labelInfo = document.createElement('div');
    labelInfo.className = 'd-flex align-items-center';
    
    if (annotation.label_name) {
        const colorBox = document.createElement('span');
        colorBox.className = 'color-box';
        colorBox.style.backgroundColor = annotation.label_color;
        labelInfo.appendChild(colorBox);
        
        const labelName = document.createElement('span');
        labelName.textContent = annotation.label_name;
        labelInfo.appendChild(labelName);
    } else {
        const noLabel = document.createElement('span');
        noLabel.className = 'text-muted';
        noLabel.textContent = 'No label set';
        labelInfo.appendChild(noLabel);
    }
    
    item.appendChild(labelInfo);
    
    // Coordinate information
    const coordInfo = document.createElement('small');
    coordInfo.className = 'text-muted';
    coordInfo.textContent = `(${annotation.x}, ${annotation.y}, ${annotation.width}, ${annotation.height})`;
    item.appendChild(coordInfo);
    
    // Click to select
    item.addEventListener('click', function() {
        selectAnnotation(annotation.id);
    });
    
    // Add to list
    annotationList.appendChild(item);
    
    // Hide "no annotations" message
    if (noAnnotationsMessage) {
        noAnnotationsMessage.style.display = 'none';
    }
    
    return item;
}

// Keyboard event handler
function handleKeyDown(e) {
    console.log('Keyboard event:', e.key);
    
    // Delete key to delete selected annotation
    if (e.key === 'Delete' && selectedAnnotationId !== null) {
        console.log('Deleting selected annotation:', selectedAnnotationId);
        deleteSelectedAnnotation();
    }
    
    // Escape key to cancel current operation
    if (e.key === 'Escape') {
        // Cancel drawing
        if (isDrawing && currentBox) {
            console.log('Cancelling drawing');
            canvas.removeChild(currentBox);
            currentBox = null;
            isDrawing = false;
        }
        
        // Deselect
        if (selectedAnnotationId !== null) {
            console.log('Deselecting annotation');
            deselectAnnotation();
        }
    }
    
    // Ctrl+S to save annotations
    if (e.key === 's' && (e.ctrlKey || e.metaKey)) {
        e.preventDefault(); // Prevent browser default save page behavior
        console.log('Saving annotations');
        saveAnnotations();
    }
    
    // Left/Right arrows to switch images
    if (e.key === 'ArrowLeft') {
        const prevButton = document.querySelector('a.btn-outline-primary[href*="annotate_image"]:not([disabled]):first-of-type');
        if (prevButton) {
            console.log('Switching to previous image');
            prevButton.click();
        }
    }
    
    if (e.key === 'ArrowRight') {
        const nextButton = document.querySelector('a.btn-outline-primary[href*="annotate_image"]:not([disabled]):last-of-type');
        if (nextButton) {
            console.log('Switching to next image');
            nextButton.click();
        }
    }
    
    // +/- to zoom
    if (e.key === '+' || e.key === '=') {
        console.log('Zoom in');
        zoomIn();
    }
    
    if (e.key === '-' || e.key === '_') {
        console.log('Zoom out');
        zoomOut();
    }
    
    // 0 to reset zoom
    if (e.key === '0') {
        console.log('Reset zoom');
        resetZoom();
    }
} 