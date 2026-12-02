function writecsvfull(T,path)
                                                                         
fid=fopen(path,'w','n','UTF-8');assert(fid>=0);cleanup=onCleanup(@()fclose(fid));
names=T.Properties.VariableNames;fprintf(fid,'%s\n',strjoin(names,','));
for r=1:height(T)
 words=cell(1,width(T));
 for c=1:width(T)
  v=T{r,c};if iscell(v),v=v{1};end
  if isnumeric(v),words{c}=sprintf('%.17g',v);elseif islogical(v),words{c}=sprintf('%d',v);else,words{c}=['"' strrep(char(string(v)),'"','""') '"'];end
 end
 fprintf(fid,'%s\n',strjoin(words,','));
end
end
