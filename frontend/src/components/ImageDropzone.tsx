import { useRef, useState } from 'react'
import type { DragEvent } from 'react'

interface ImageDropzoneProps {
  preview: string | null
  onChange: (file: File) => void
  onRemove: () => void
}

export default function ImageDropzone({
  preview,
  onChange,
  onRemove,
}: ImageDropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [dragging, setDragging] = useState(false)
  const [error, setError] = useState('')

  // Validate selected image
  function selectImage(file?: File) {
    if (!file) return

    if (!file.type.startsWith('image/')) {
      setError('Please select an image file.')
      return
    }

    setError('')
    onChange(file)
  }

  // Handle dropped image
  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault()
    setDragging(false)
    selectImage(event.dataTransfer.files[0])
  }

  return (
    <div className="image-upload">
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        hidden
        onChange={event => {
          selectImage(event.target.files?.[0])
          event.target.value = ''
        }}
      />

      <div
        className={`image-dropzone ${dragging ? 'dragging' : ''}`}
        onDragOver={event => {
          event.preventDefault()
          setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
      >
        <button
          type="button"
          className="image-dropzone-trigger"
          onClick={() => inputRef.current?.click()}
        >
          {preview ? (
            <img src={preview} alt="Selected image" />
          ) : (
            <>
              <span>Drag and drop an image</span>
              <small>or click to browse</small>
            </>
          )}
        </button>

        {preview && (
          <button
            type="button"
            className="image-remove"
            onClick={onRemove}
            aria-label="Remove image"
          >
            ×
          </button>
        )}
      </div>

      {error && <p role="alert">{error}</p>}
    </div>
  )
}