function writejson(path,value)
folder=fileparts(path);if ~isempty(folder) && ~isfolder(folder),mkdir(folder);end
f=fopen(path,'w','n','UTF-8');assert(f>=0);c=onCleanup(@()fclose(f));fprintf(f,'%s\n',jsonencode(value,PrettyPrint=true));
end
