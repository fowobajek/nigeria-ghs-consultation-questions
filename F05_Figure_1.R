#!/usr/bin/env Rscript
# Use a private results directory or the reviewed aggregate display file.
study <- "F05"
a <- commandArgs(trailingOnly=TRUE)
if(length(a)!=2L) stop("Supply the results directory or aggregate CSV, then a new figure directory.")
dest <- a[2]
if(file.exists(dest) || !dir.create(dest,recursive=TRUE,mode="0700")) stop("Choose a new directory")
src <- function(file) read.csv(file,colClasses="character",check.names=FALSE,na.strings=NULL)
if(dir.exists(a[1])){
  loadcsv <- function(f) src(file.path(a[1],paste0(f,".csv")))
  s <- loadcsv("survey_estimates")
  # Freeze output schema so a row change cannot silently move an estimate.
  stopifnot(identical(s$measure,c("Primary: leading-condition minus general consultation","General consultation within paired domain","Condition-specific provider within paired domain","Agree on consultation","General 0 / condition-specific 0","General 0 / condition-specific 1","General 1 / condition-specific 0","General 1 / condition-specific 1","Paired difference: self report","Paired difference: direct Q5 positive","s3q9_1 2. TRADITIONAL HEALER","s3q9_1 3. DOCTOR","s3q9_1 4. DENTIST","s3q9_1 5. NURSE","s3q9_1 6. MEDICAL ASST","s3q9_1 7. MIDWIFE","s3q9_1 8. PHARMACIST","s3q9_1 9. TBA","s3q9_1 10. SPIRITUALIST","s3q9_1 11. CHEMIST/PMV","s3q9_1 12. CHEW","s3q9_1 13. JCHEW","s3q9_1 15. LAB SCIENTIST/TECHNICIAN","s3q9_1 16. AUXILIARY NURSE/MIDWIFE","s3q9_1 96. OTHER (SPECIFY)","s3q10 1. HOSPITAL","s3q10 3. PHARMACY","s3q10 4. CHEMIST SHOP (DRUG SHOP)","s3q10 5. CLINIC/PRIMARY HEALTH CENTER (PHC)","s3q10 6. MATERNITY HOME/ MATERNAL AND CHILD HEALTH POST","s3q10 8. CONSULTANT'S HOME","s3q10 9. PATIENT'S  HOME","s3q10 10. TRADITIONAL HEALER/SPIRITUALIST'S HOME/FACILITY","s3q10 11. FAITH BASED FACILITY","s3q10 12. MEDICAL LABORATORY","s3q10 96. OTHER(SPECIFY)","Any general consultation in four weeks, roster","Admission during preceding 12 months","Nights among admitted members")))
  i <- seq_len(nrow(s))
  d <- data.frame(study=study,key=i,s[,c("measure","n","PSUs","unit","estimate","lower95","upper95","status")])
  d[d$status=="empty domain",c("n","PSUs")] <- ""
  d[25,c("estimate","lower95","upper95")] <- ""
  d$status[25] <- "complementary suppression"
} else d <- src(a[1])
stopifnot(all(d$study==study),!anyDuplicated(d$key))
write.csv(d,file.path(dest,paste0(study,"_Aggregate.csv")),row.names=FALSE,na="")
ink <- "#132F42"; teal <- "#006D70"; pale <- "#D7E2E6"; warm <- "#A9471F"
pdf(file.path(dest,paste0(study,"_Figure_1.pdf")),width=7.1,height=2.85,pointsize=11,useDingbats=FALSE)
par(family="Helvetica",fg=ink,col.axis=ink,col.lab=ink,xaxs="i",yaxs="i",las=1)
s <- d[match(c(1,9,10),d$key),]
v <- as.numeric(s$estimate); l <- as.numeric(s$lower95); h <- as.numeric(s$upper95)
stopifnot(all(is.finite(c(v,l,h))),all(l<=v & v<=h))
labels <- c("All paired records","Self-reports","Explicit Q5 yes")
y <- rev(seq_along(v))
ticks <- pretty(c(0,h),n=5); end <- max(ticks)
par(mar=c(3.2,0.2,0.3,0.3))
plot.new();plot.window(xlim=c(-.69*end,1.43*end),ylim=c(.4,max(y)+.7))
abline(v=ticks,col=pale)
segments(0,y,end,y,col="#EFF3F5")
segments(l,y,h,y,col=teal,lwd=2)
segments(l,y-.09,l,y+.09,col=teal);segments(h,y-.09,h,y+.09,col=teal)
points(v,y,pch=21,bg=ink,col="white",cex=1.45)
text(-.68*end,y,labels,adj=0,cex=.91,col=ink)
text(1.40*end,y,sprintf("%.2f",v),adj=1,font=2,col=ink)
axis(1,at=ticks,tck=-.015,col=pale,cex.axis=.9)
mtext("Leading condition minus general consultation (percentage points)",side=1,line=2.15,cex=.92,col=ink)
invisible(dev.off())
