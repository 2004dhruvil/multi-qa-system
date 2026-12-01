import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { UploadCloud, X, File, Loader2 } from 'lucide-react';
import toast from 'react-hot-toast';

const FileUpload = ({ onUpload, existingDocs = [] }) => {
  const [files, setFiles] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [progress, setProgress] = useState(0);

  const onDrop = useCallback(acceptedFiles => {
    setFiles(prev => {
      // 1. Check if user already uploaded this file previously
      const alreadyUploaded = acceptedFiles.filter(file =>
        existingDocs.some(doc => doc.filename.toLowerCase() === file.name.toLowerCase())
      );
      if (alreadyUploaded.length > 0) {
        alreadyUploaded.forEach(f => {
          toast.error(`"${f.name}" has already been uploaded by you.`);
        });
      }

      // Filter out already uploaded files
      const notUploadedYet = acceptedFiles.filter(file =>
        !existingDocs.some(doc => doc.filename.toLowerCase() === file.name.toLowerCase())
      );

      // 2. Check if file is already selected in the current queue
      const existingInQueue = new Set(prev.map(f => f.name.toLowerCase()));
      const duplicatesInQueue = notUploadedYet.filter(file => existingInQueue.has(file.name.toLowerCase()));
      if (duplicatesInQueue.length > 0) {
        duplicatesInQueue.forEach(f => {
          toast.error(`"${f.name}" is already selected in your upload list.`);
        });
      }

      const validFiles = notUploadedYet.filter(file => !existingInQueue.has(file.name.toLowerCase()));
      return [...prev, ...validFiles];
    });
  }, [existingDocs]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] }
  });

  const removeFile = (index) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  const handleUpload = async () => {
    if (!files.length) return;
    setIsUploading(true);
    setProgress(0);
    try {
      await onUpload(files, (e) => {
        if (e.total) {
          setProgress(Math.round((100 * e.loaded) / e.total));
        }
      });
      setFiles([]);
    } catch (err) {
      // On error, keep files in list so user can see and adjust
    } finally {
      setIsUploading(false);
      setProgress(0);
    }
  };

  return (
    <div className="glass rounded-2xl p-6 mb-8 border border-slate-700/50">
      <div 
        {...getRootProps()} 
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200 ${
          isDragActive ? 'border-indigo-500 bg-indigo-500/10' : 'border-slate-700 hover:border-slate-500 hover:bg-slate-800/30'
        }`}
      >
        <input {...getInputProps()} />
        <UploadCloud className={`w-12 h-12 mx-auto mb-4 ${isDragActive ? 'text-indigo-400' : 'text-slate-400'}`} />
        <p className="text-lg font-medium text-slate-200">Drag & drop PDF files here</p>
        <p className="text-sm text-slate-500 mt-2">or click to browse from your computer</p>
      </div>

      {files.length > 0 && (
        <div className="mt-6 space-y-3">
          <h3 className="text-sm font-medium text-slate-400">Selected Files ({files.length})</h3>
          <div className="max-h-48 overflow-y-auto pr-2 space-y-2">
            {files.map((file, i) => (
              <div key={i} className="flex items-center justify-between p-3 bg-surface-900 rounded-lg border border-slate-800">
                <div className="flex items-center gap-3 overflow-hidden">
                  <File className="w-5 h-5 text-blue-400 shrink-0" />
                  <div className="truncate">
                    <p className="text-sm text-slate-200 truncate">{file.name}</p>
                    <p className="text-xs text-slate-500">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                  </div>
                </div>
                {!isUploading && (
                  <button onClick={() => removeFile(i)} className="p-1 text-slate-500 hover:text-red-400 transition-colors">
                    <X className="w-4 h-4" />
                  </button>
                )}
              </div>
            ))}
          </div>

          <div className="pt-4 flex items-center gap-4">
            <button
              onClick={handleUpload}
              disabled={isUploading}
              className="flex-1 bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-medium py-2.5 rounded-lg hover:from-indigo-500 hover:to-purple-500 transition-all flex justify-center items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isUploading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Uploading... {progress}%
                </>
              ) : 'Upload Files'}
            </button>
            {isUploading && (
              <div className="w-full h-1.5 bg-surface-900 rounded-full overflow-hidden absolute bottom-0 left-0">
                <div className="h-full bg-indigo-500 transition-all duration-300" style={{ width: `${progress}%` }} />
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default FileUpload;
